"""Deterministic engineering-document review against fictional shop rules.

Every release verdict clears only this documented screen. Geometry, tooling,
process capability, and any authorization to manufacture remain outside it.
"""
from __future__ import annotations

import json
from math import isclose, radians, sqrt
from pathlib import Path

_RELEASE = "Proceed to the next documentation gate within this review scope."
_EVIDENCE_GAP = "Obtain the missing or revised evidence from the responsible engineer."
_DOC_FIELDS = ("part_number", "part_revision", "material", "stock_thickness_mm")


def load_cases(directory=None):
    """Read the JSON case files in display order."""
    folder = Path(directory) if directory is not None else Path(__file__).with_name("cases")
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(folder.glob("*.json"))
    ]


def _result(case, verdict, evidence, action):
    return dict(verdict=verdict, evidence=evidence, action=action, revision=case["revision"])


def review_bom(case):
    """Check that the drawing, BOM and route describe the same active part."""
    documents = case["documents"]
    policy = case["policy"]
    evidence = [f"{policy['document_rule']}: drawing is the baseline for part, revision, material and stock thickness (mm)."]
    missing = []
    conflicts = []
    for role in ("drawing", "bom", "route"):
        doc = documents.get(role, {})
        for field in ("ref", *_DOC_FIELDS):
            if doc.get(field) is None or doc.get(field) == "":
                missing.append(f"{doc.get('ref', role)} has no {field}.")
    drawing = documents.get("drawing", {})
    drawing_rev = drawing.get("part_revision")
    if drawing_rev is not None and drawing_rev != case["revision"]:
        missing.append(f"{drawing.get('ref', 'drawing')} references {drawing_rev}; packet selects {case['revision']}.")
    for role in ("bom", "route"):
        doc = documents.get(role, {})
        for field in _DOC_FIELDS:
            baseline = drawing.get(field)
            value = doc.get(field)
            if value is not None and baseline is not None:
                finding = f"{doc.get('ref', role)} {field}={value}; {drawing.get('ref', 'drawing')} {field}={baseline}."
                if value != baseline:
                    conflicts.append(finding)
                else:
                    evidence.append(finding)
    evidence.extend(missing + conflicts)
    if missing:
        return _result(case, "human_review", evidence, "Confirm the active baseline and complete the missing document fields.")
    if conflicts:
        return _result(case, "correct", evidence, "Reconcile the listed BOM or route fields with the controlled drawing and repeat review.")
    return _result(case, "release", evidence, _RELEASE)


def _measured(value, limit, *, minimum):
    if isclose(value, limit, rel_tol=0.0, abs_tol=1e-9):
        return True
    return value > limit if minimum else value < limit


def _bend(p, rule):
    if p["length_reference"] != "straight_to_tangent":
        return "human_review", [f"Dimension reference is {p['length_reference']}; the rule requires straight lengths to tangency."], "Obtain tangent dimensions or an explicitly approved conversion."
    if p["coupon_part_revision"] != p["part_revision"] or p["coupon_setup"] != p["planned_setup"]:
        return "human_review", [f"Coupon {p['coupon_ref']} covers revision {p['coupon_part_revision']} / {p['coupon_setup']}; planned {p['part_revision']} / {p['planned_setup']}."], "Obtain a K factor qualified for the planned setup and revision."
    arc = radians(p["turn_deg"]) * (p["inside_radius_mm"] + p["coupon_k"] * p["thickness_mm"])
    flat = p["straight_a_mm"] + p["straight_b_mm"] + arc
    error = abs(flat - p["declared_flat_mm"])
    evidence = [
        f"Coupon {p['coupon_ref']} provides K={p['coupon_k']}; neutral arc = radians({p['turn_deg']} deg) × ({p['inside_radius_mm']} mm + K × {p['thickness_mm']} mm) = {arc:.3f} mm.",
        f"Tangent straights {p['straight_a_mm']} + {p['straight_b_mm']} mm plus neutral arc = {flat:.3f} mm; declared {p['declared_flat_mm']:.3f} mm; difference {error:.3f} mm vs. allowed {rule['max_flat_error_mm']:.3f} mm.",
    ]
    return ("release" if _measured(error, rule["max_flat_error_mm"], minimum=False) else "correct", evidence, "Revise the flat length using the qualified neutral arc and tangent references.")


def _mill(p, rule):
    if p["geometry"] != "concave_planar_wall" or p["approach"] != "axial":
        return "human_review", ["The observed corner or tool approach is outside the planar axial-milling model."], "Confirm geometry and machining strategy before applying the radius rule."
    smallest_corner = p["corner_nominal_mm"] - p["corner_minus_mm"]
    largest_cutter = p["cutter_max_diameter_mm"] / 2
    required = largest_cutter + rule["radial_reserve_mm"]
    evidence = [f"Minimum in-plane corner radius = {p['corner_nominal_mm']} − {p['corner_minus_mm']} = {smallest_corner:.3f} mm; maximum cutter radius = {largest_cutter:.3f} mm; rule requires {required:.3f} mm with radial reserve. Floor fillet is outside this calculation."]
    return ("release" if _measured(smallest_corner, required, minimum=True) else "correct", evidence, "Revise the in-plane internal radius or specify a smaller qualified cutter in the route.")


def _draft(p, rule):
    if p["pull_model"] != "straight_pull" or p["surface_finish"] not in rule["minimum_deg_by_finish"]:
        return "human_review", [f"Pull model {p['pull_model']}; finish {p['surface_finish']} has no applicable draft rule."], "Confirm straight-pull direction and surface finish with tooling engineering."
    minimum = rule["minimum_deg_by_finish"][p["surface_finish"]]
    worst = p["nominal_signed_deg"] - p["minus_deg"]
    evidence = [f"Signed draft to {p['pull_direction']} at {p['face']} = {p['nominal_signed_deg']} − {p['minus_deg']} = {worst:.3f} deg worst case; {p['surface_finish']} requires {minimum:.3f} deg under this synthetic rule."]
    return ("release" if _measured(worst, minimum, minimum=True) else "correct", evidence, "Revise draft or select an approved finish, then rescreen, including the pull direction.")


def _wall(p, rule):
    if p["section_basis"] != "normal_thickness":
        return "human_review", [f"Thickness section is {p['section_basis']}; normal-to-wall readings are required."], "Provide a local normal section through the wall and boss junction."
    minimum_base = p["wall_mm"] - p["wall_minus_mm"]
    max_local = p["junction_mm"] + p["junction_plus_mm"]
    ratio = max_local / minimum_base
    threshold = rule["max_local_to_wall"]
    evidence = [
        f"{p['section_ref']}: junction max {max_local:.3f} mm / wall min {minimum_base:.3f} mm = {ratio:.3f}; limit {threshold:.3f}.",
        "The ratio screens local section growth; resin, cooling and cosmetic behavior require separate review.",
    ]
    return ("release" if _measured(ratio, threshold, minimum=False) else "correct", evidence, "Revise the junction geometry or obtain an approved exception for this section before rescreening.")


def _draw(p, rule):
    if p["model"] != "unflanged_cylinder_constant_thickness_mid_surface":
        return "human_review", [f"Geometry/material model is {p['model']}; a constant-thickness, unflanged cylinder is required."], "Obtain a drawing-specific blank study; the simple area comparison is insufficient."
    diameter, height = p["mid_diameter_mm"], p["straight_height_mm"]
    ideal = sqrt(diameter**2 + 4 * diameter * height)
    evidence = [
        f"Ideal mid-surface area gives blank diameter sqrt({diameter}² + 4 × {diameter} × {height}) = {ideal:.3f} mm; wall area is supplied from the annulus outside the bottom footprint.",
        "The screen omits corner and trim geometry, thinning, draw ratio limits and tooling; it cannot qualify a tooling or production blank.",
    ]
    if p["intended_use"] != "study_only":
        return "human_review", evidence, "Replace the manufacturing value with a process-engineer-reviewed blank study."
    error = abs(ideal - p["reported_ideal_mm"])
    evidence.append(f"Reported {p['reported_ideal_mm']:.3f} mm differs by {error:.3f} mm; allowed arithmetic error is {rule['max_arithmetic_error_mm']:.3f} mm.")
    return ("release" if _measured(error, rule["max_arithmetic_error_mm"], minimum=False) else "correct", evidence, "Correct the ideal study diameter without counting the annulus twice.")


def _socket(p, rule):
    if p["pose"] != "final_axial_insertion" or p["obstacle"] != "flat_parallel_wall":
        return "human_review", [f"Pose {p['pose']} or obstacle {p['obstacle']} is outside the axial one-wall model."], "Supply the assembly sequence and clearance envelope for the actual insertion path."
    worst_distance = p["axis_to_wall_mm"] - p["axis_to_wall_minus_mm"]
    radius = p["socket_max_diameter_mm"] / 2
    clearance = worst_distance - radius
    margin = rule["minimum_clearance_mm"]
    if clearance < -1e-9:
        mechanism = "Interference at the limiting pose."
    elif isclose(clearance, 0.0, rel_tol=0.0, abs_tol=1e-9):
        mechanism = "Tangency at the limiting pose."
    elif not _measured(clearance, margin, minimum=True):
        mechanism = "Positive clearance below reserve."
    else:
        mechanism = "Clearance meets reserve."
    evidence = [f"Minimum axis-to-wall distance {worst_distance:.3f} mm − maximum socket radius {radius:.3f} mm = {clearance:.3f} mm; reserve {margin:.3f} mm. {mechanism}"]
    return ("release" if _measured(clearance, margin, minimum=True) else "correct", evidence, "Revise the wall offset or specify a smaller qualified tool envelope and repeat the clearance check.")


_CHECKS = {
    "bend": _bend, "milling": _mill, "draft": _draft,
    "wall": _wall, "draw": _draw, "socket": _socket,
}


def verify_process(case):
    """Independently screen one process operation without BOM assumptions."""
    process = case["process"]
    rule = case["policy"]["process_rule"]
    evidence = [f"{process.get('ref', 'Process record')} against {rule['ref']}: {rule['scope']}",
                f"Context reference for method only: {rule['method_reference']}"]
    if process.get("part_revision") != case["revision"]:
        evidence.append(f"Process record covers {process.get('part_revision')}; active revision is {case['revision']}.")
        return _result(case, "human_review", evidence, _EVIDENCE_GAP)
    checks = _CHECKS.get(process.get("kind"))
    if checks is None:
        return _result(case, "human_review", evidence + ["No screen applies to this operation."], _EVIDENCE_GAP)
    try:
        verdict, findings, action = checks(process, rule)
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
        return _result(case, "human_review", evidence + [f"Process check has incomplete or invalid evidence: {error}."], _EVIDENCE_GAP)
    return _result(case, verdict, evidence + findings, _RELEASE if verdict == "release" else action)

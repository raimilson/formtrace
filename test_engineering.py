"""Proof checks for the synthetic engineering documentation screens."""
from copy import deepcopy
import unittest

from engineering import load_cases, review_bom, verify_process


class EngineeringReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {case["id"]: case for case in load_cases()}

    def case(self, number):
        return deepcopy(self.cases[f"SYW-{number:02}"])

    def test_fixtures_and_independent_outcomes(self):
        expected = [
            ("release", "release"), ("correct", "human_review"),
            ("release", "correct"), ("release", "release"),
            ("release", "correct"), ("human_review", "human_review"),
            ("correct", "correct"), ("release", "release"),
            ("release", "correct"), ("correct", "human_review"),
            ("release", "correct"), ("correct", "release"),
        ]
        self.assertEqual(len(load_cases()), len(self.cases))
        self.assertEqual(len(self.cases), len(expected))
        for number, (bom, process) in enumerate(expected, 1):
            with self.subTest(number=number):
                case = self.case(number)
                for result, verdict in ((review_bom(case), bom), (verify_process(case), process)):
                    self.assertEqual(result["revision"], case["revision"])
                    self.assertEqual(result["verdict"], verdict)
                    self.assertTrue(result["action"])
                    self.assertTrue(all(isinstance(item, str) and item for item in result["evidence"]))

    def test_bend_reference_and_setup_change_outcome(self):
        case = self.case(1)
        self.assertIn("45.376 mm", " ".join(verify_process(case)["evidence"]))
        case["id"] = "BLIND"
        case["process"]["declared_flat_mm"] = 42.4  # Dry sum of the two tangents.
        self.assertEqual(verify_process(case)["verdict"], "correct")
        case["process"]["declared_flat_mm"] = 44.757  # Tangents plus inside arc.
        self.assertEqual(verify_process(case)["verdict"], "correct")
        case["process"]["coupon_setup"] = "different-die"
        self.assertEqual(verify_process(case)["verdict"], "human_review")

    def test_floor_radius_does_not_fix_planar_corner(self):
        case = self.case(3)
        case["process"]["floor_fillet_mm"] = 5
        self.assertEqual(verify_process(case)["verdict"], "correct")
        case["process"]["corner_nominal_mm"] = 3.14
        self.assertEqual(verify_process(case)["verdict"], "release")

    def test_signed_draft_and_texture(self):
        case = self.case(5)
        process = case["process"]
        process["surface_finish"] = "satin"
        self.assertEqual(verify_process(case)["verdict"], "release")
        process["nominal_signed_deg"] *= -1
        self.assertEqual(verify_process(case)["verdict"], "correct")

    def test_wall_ratio_uses_full_section_and_worst_case(self):
        case = self.case(7)
        result = verify_process(case)
        self.assertIn("1.516", " ".join(result["evidence"]))
        case["process"]["section_basis"] = "oblique"
        self.assertEqual(verify_process(case)["verdict"], "human_review")

    def test_ideal_blank_math_and_intended_use_are_separate(self):
        case = self.case(9)
        self.assertIn("59.176 mm", " ".join(verify_process(case)["evidence"]))
        case["process"]["reported_ideal_mm"] = 59.18
        self.assertEqual(verify_process(case)["verdict"], "release")
        case["process"]["intended_use"] = "manufacturing_blank"
        self.assertEqual(verify_process(case)["verdict"], "human_review")

    def test_socket_interference_tangency_and_positive_clearance(self):
        case = self.case(11)
        process = case["process"]
        for distance, verdict, finding in [
            (9.35, "correct", "Interference"),
            (9.38, "correct", "Tangency"),
            (9.76, "correct", "Positive clearance below reserve"),
            (9.93, "release", "Clearance meets reserve"),
        ]:
            with self.subTest(distance=distance):
                process["axis_to_wall_mm"] = distance
                result = verify_process(case)
                self.assertEqual(result["verdict"], verdict)
                self.assertIn(finding, " ".join(result["evidence"]))

    def test_consistent_process_does_not_fix_bom_and_action_is_data_driven(self):
        case = self.case(12)
        self.assertEqual(verify_process(case)["verdict"], "release")
        self.assertEqual(review_bom(case)["verdict"], "correct")
        case["documents"]["bom"]["part_revision"] = case["revision"]
        self.assertEqual(review_bom(case)["verdict"], "release")
        case["process"]["part_revision"] = "A"
        self.assertEqual(verify_process(case)["verdict"], "human_review")
        self.assertEqual(review_bom(case)["verdict"], "release")


if __name__ == "__main__":
    unittest.main()

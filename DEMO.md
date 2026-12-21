# FormTrace demo

1. Open `docs/index.html` at **SYW-12**. The reference run covers 12 synthetic manufacturing decisions.
2. Point to the process reviewer. Minimum axis-to-wall distance is 9.750 mm and maximum socket radius is 9.100 mm, leaving 0.650 mm. The documented reserve is 0.550 mm.
3. Point to the BOM reviewer. The drawing and route identify revision F. The BOM still identifies E. Show Meko's matching write and retrieval IDs and the combined correction verdict.
4. Select **Compare corrected BOM**. The second real Meko run uses revision F for the BOM while the geometric check stays unchanged. The combined verdict is release for the document gate.
5. Show the native Meko turn or the CLI replay command and the count of 12 verified decisions. Close on the source evidence that supports the result.

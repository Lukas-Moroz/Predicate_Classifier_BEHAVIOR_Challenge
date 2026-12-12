# Reserved task set v3

Frozen 2026-12-02 before this workstream generated labels. Reserve tasks 11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96.

Adopt the draft inventory-only selection (seed 20261202, NumPy RandomState). Keep the six legacy tasks, reserve the smallest entirely unlabelled scene with at least five tasks (hotel_suite_large), sample one state-labelable unlabelled task from each remaining unrepresented scene in sorted scene order, and add a cooked-goal task if necessary for thermal representation. The inventory reports 85 directly inspected episode metadata chunks. Availability for the other 15 still needs direct confirmation.

Builders assign reserved tasks test_heldout_task. Overnight model inputs exclude the reserved tasks before feature extraction. The launcher stages only development episodes.

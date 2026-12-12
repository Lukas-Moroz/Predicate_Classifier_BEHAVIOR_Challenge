# Coverage inventory: 100 BEHAVIOR challenge tasks (2026-12-02)

Sources: BDDL goals = `bddl_predicate_coverage/results/task_predicate_matrix.csv` (problem0, official compile); grounded atoms = `goal_atoms.json` (`goal_atoms.py`);
scenes = `docs/challenge/task_data.json`; demo counts = HF demos meta (85 of 100 chunks read locally, all 200 episodes/task; 20,000 total);
raw recordings = `raw_scan/` (first episode of every task fetched, 0 errors; `raw_scan_summary.csv`); what is labelled = `labelled_existing.json`
(read from train_sets/open_v2, inside_v2, toggled_v1, data_relational/ontop_v2). Full table: `INVENTORY.csv` (one row per task).

## Headline

- 100 tasks, 7 scenes (house_single_floor 34, house_double_floor_lower 32, house_double_floor_upper 10, restaurant_diner 8, Rs_int 6, hotel_suite_large 5, office_cubicles_right 5), 200 demos each (20,000).
- Goal predicates (tasks containing each): inside 54, ontop 40, open 22, nextto 16, covered 13, real 9, toggled_on 7, cooked 6, contains 4, attached 4, under 4, touching 3, frozen 2, on_fire 1, filled 1.
- Labelled today: open 28 tasks (24 pool + 11, 82, 83, 86 held out), inside 7 (50, 54, 62, 67, 70, 91 + 85 held out), toggled_on 4 (0, 70, 77 + 89 held out),
  ontop/nextto/touching/under 3 (67, 70 + 85 held out). 33 of 100 tasks have any label.
- Recordings: OmniGibson 3.8.0 in 50 tasks, 3.7.0-alpha in 31, 1.2.0-alpha in 19 (oldest; replay with 3.9.2 untested). Raw hdf5 median 49 MB/episode (mean 90, max 1.3 GB).
- 25 tasks have wildcard goal objects (e.g. `cabinet.n.01_*` = any cabinet): label builders must query every instance of that category.

## Label-cost classes (how a frame label can be obtained from the recordings)

| class | predicates | tasks with >=1 such goal atom | how | feasibility |
|---|---|---|---|---|
| A joint/state | open, toggled_on | 28 | joint positions / ToggledOn bit in raw state, offline CPU | proven (open_v2, toggled_v1); new OPEN categories: washer proof below |
| A thermal | cooked, frozen, on_fire | 9 | Temperature/MaxTemperature in raw state, CPU | labels feasible (data_state/FEASIBILITY.md); visual support doubtful (frozen nearly invisible) |
| B pose geometry | inside (+ nextto, under: '?') | 54 (+16) | recorded poses + asset cavity hulls / AABBs, offline CPU | inside proven for 7 tasks; each new container asset needs hull + version check; nextto/under offline rule not yet verified |
| C contact replay | ontop, touching | 42 | GPU replay with contacts (data_relational/replay_relations_task.py) | proven for 67/70/85; 25-60 min GPU/episode; per-task archived-asset binds |
| D particles | covered, contains, filled | 17 | particle-system state | no decoder; not planned |
| E attachment | attached | 4 | attachment joints | not planned |
| F existence | real | 9 | object (dis)appears (slicing/cooking) | not a visual state; not planned |

Tasks whose WHOLE goal is labelable with classes A+B only: 35; with A+B+C: 74.

## OPEN exclusions (from data_open_v2/DATA_REPORT.md) and what the scan adds

- Excluded categories (targets): oven, washer (31-33), toolbox (19, 71, 75), laptop, door (13-16, 61, 65, 84, 94, 98), car (13, 65), sliding door (27, 66, 74),
  recycling bin (61, 68), flip-up countertop (85); task 4 (held-out cabinet model lkxmne).
- Two excluded tasks also have a HANDLED-category target: 14 (fridge_petcxr_0) and 33 (bottom_cabinet_no_top_gjrero_0) -> added in open_v3.
- Washer proof (task 31, ep 00310010, `open_ext/evidence/proof_washer_task31_ep00310010.json`): j_door revolute 0-115 deg from the asset USD;
  Open rule (> lower + 5% of range) gives 2 flips (open at row 1303, closed at row 11712), 80% of rows open, 73 rows within +-2.5% of threshold.
  Box metadata (bbox_size, base_link_offset) exists for washer, oven, door, sliding_door, car, toolbox, so projected crops use the same code.
  NOT yet done: projected-crop/visual QC, archived 3.7.2rc1 limits for 3.7.0-alpha recordings, query texts, BDDL alias map.

## Per task (abridged; see INVENTORY.csv)

| task | id | scene | goal predicates | labelled | notes |
|---|---|---|---|---|---|
| 0 | turning_on_radio | house_double_floor_lower | toggled_on | toggled_on=toggled_v1:6ep:test_episode/train/val |  |
| 1 | picking_up_trash | house_double_floor_lower | inside | - |  |
| 2 | putting_away_Halloween_decorations | house_double_floor_lower | inside|open|nextto | open=open_v2:8ep:test_episode/train/val |  |
| 3 | cleaning_up_plates_and_food | house_double_floor_lower | inside|ontop|open | open=open_v2:6ep:test_episode/train/val |  |
| 4 | can_meat | house_single_floor | inside|open | - | OPEN excluded: held-out cabinet model lkxmne |
| 5 | setting_mousetraps | house_double_floor_upper | ontop|nextto|under | - |  |
| 6 | hiding_Easter_eggs | house_double_floor_lower | inside|ontop|nextto | - |  |
| 7 | picking_up_toys | house_single_floor | inside | - |  |
| 8 | rearranging_kitchen_furniture | house_double_floor_lower | inside|open | open=open_v2:10ep:test_episode/train/val |  |
| 9 | putting_up_Christmas_decorations_inside | house_single_floor | ontop|nextto|under|touching | - |  |
| 10 | set_up_a_coffee_station_in_your_kitchen | house_single_floor | ontop|nextto | - |  |
| 11 | putting_dishes_away_after_cleaning | house_single_floor | inside|open | open=open_v2:8ep:test_heldout_task |  |
| 12 | preparing_lunch_box | house_single_floor | inside|open | open=open_v2:6ep:test_episode/train/val |  |
| 13 | loading_the_car | house_double_floor_lower | inside | - | OPEN excluded: target category not handled (oven/washer/tool |
| 14 | carrying_in_groceries | house_double_floor_lower | inside|open | - | OPEN excluded: target category not handled (oven/washer/tool |
| 15 | bringing_in_wood | house_double_floor_lower | ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 16 | moving_boxes_to_storage | house_double_floor_lower | ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 17 | bringing_water | house_single_floor | ontop|open | open=open_v2:6ep:test_episode/train/val |  |
| 18 | tidying_bedroom | house_single_floor | ontop|nextto | - |  |
| 19 | outfit_a_basic_toolbox | house_single_floor | inside|ontop|open | - | OPEN excluded: target category not handled (oven/washer/tool |
| 20 | sorting_vegetables | house_single_floor | inside | - |  |
| 21 | collecting_childrens_toys | house_single_floor | inside | - |  |
| 22 | putting_shoes_on_rack | house_double_floor_lower | nextto|touching | - |  |
| 23 | boxing_books_up_for_storage | house_double_floor_upper | inside | - |  |
| 24 | storing_food | house_single_floor | inside | open=open_v2:6ep:test_episode/train/val |  |
| 25 | clearing_food_from_table_into_fridge | house_double_floor_lower | inside|open | open=open_v2:8ep:test_episode/train/val |  |
| 26 | assembling_gift_baskets | house_double_floor_lower | inside | - |  |
| 27 | sorting_household_items | house_single_floor | inside|ontop|nextto|under | - | OPEN excluded: target category not handled (oven/washer/tool |
| 28 | getting_organized_for_work | house_double_floor_upper | ontop|nextto|under | - |  |
| 29 | clean_up_your_desk | house_single_floor | inside|ontop|open | - | OPEN excluded: target category not handled (oven/washer/tool |
| 30 | setting_the_fire | house_double_floor_lower | inside|ontop|toggled_on|on_fire | - |  |
| 31 | clean_boxing_gloves | house_single_floor | covered | - | OPEN excluded: target category not handled (oven/washer/tool |
| 32 | wash_a_baseball_cap | house_single_floor | covered | - | OPEN excluded: target category not handled (oven/washer/tool |
| 33 | wash_dog_toys | house_single_floor | covered | - | OPEN excluded: target category not handled (oven/washer/tool |
| 34 | hanging_pictures | house_double_floor_lower | attached | - |  |
| 35 | attach_a_camera_to_a_tripod | house_double_floor_upper | attached | - |  |
| 36 | clean_a_patio | house_double_floor_lower | covered | - |  |
| 37 | clean_a_trumpet | house_double_floor_upper | covered | - |  |
| 38 | spraying_for_bugs | house_double_floor_lower | covered | - |  |
| 39 | spraying_fruit_trees | house_double_floor_lower | covered | - |  |
| 40 | make_microwave_popcorn | house_double_floor_lower | real|contains | open=open_v2:6ep:test_episode/train/val |  |
| 41 | cook_cabbage | house_single_floor | real|contains | open=open_v2:6ep:test_episode/train/val |  |
| 42 | chop_an_onion | house_double_floor_lower | inside|real|contains | - |  |
| 43 | slicing_vegetables | house_single_floor | open|real | open=open_v2:6ep:test_episode/train/val |  |
| 44 | chopping_wood | house_double_floor_lower | real | - |  |
| 45 | cook_hot_dogs | house_single_floor | cooked | open=open_v2:6ep:test_episode/train/val |  |
| 46 | cook_bacon | house_single_floor | open|cooked | open=open_v2:6ep:test_episode/train/val |  |
| 47 | freeze_pies | house_single_floor | inside|open|frozen | open=open_v2:6ep:test_episode/train/val |  |
| 48 | canning_food | house_single_floor | inside|open|real|contains|filled | open=open_v2:6ep:test_episode/train/val |  |
| 49 | make_pizza | house_double_floor_lower | ontop|real | open=open_v2:6ep:test_episode/train/val |  |
| 50 | freeze_fruit | house_single_floor | inside|open | inside=inside_v2:8ep:test_episode/train/val; open=open_v2:8ep:test_episode/train/val |  |
| 51 | cook_a_brisket | house_double_floor_lower | ontop|cooked | open=open_v2:6ep:test_episode/train/val |  |
| 52 | sorting_bottles_cans_and_paper | house_double_floor_lower | inside | - |  |
| 53 | tidying_living_room | house_double_floor_upper | inside|ontop | - |  |
| 54 | putting_away_toys | house_single_floor | inside | inside=inside_v2:8ep:test_episode/train/val |  |
| 55 | re_shelving_library_books | house_double_floor_upper | inside | - |  |
| 56 | make_rose_centerpieces | house_double_floor_lower | inside|ontop | - |  |
| 57 | sweeping_garage | house_double_floor_lower | covered | - |  |
| 58 | stacking_wood | house_single_floor | touching | - |  |
| 59 | organizing_art_supplies | house_double_floor_upper | inside|ontop | - |  |
| 60 | scrubbing_bathroom_floor | house_single_floor | covered | - |  |
| 61 | bringing_paper_to_recycling | house_double_floor_lower | inside|open | - | OPEN excluded: target category not handled (oven/washer/tool |
| 62 | halve_an_egg | house_single_floor | inside|ontop|real | inside=inside_v2:8ep:test_episode/train/val; open=open_v2:8ep:test_episode/train/val |  |
| 63 | installing_smoke_detectors | house_double_floor_lower | attached | - |  |
| 64 | setting_the_table | house_single_floor | ontop|nextto | open=open_v2:6ep:test_episode/train/val |  |
| 65 | unloading_the_car | house_double_floor_lower | nextto | - | OPEN excluded: target category not handled (oven/washer/tool |
| 66 | turning_out_all_lights_before_sleep | house_single_floor | toggled_on | - | OPEN excluded: target category not handled (oven/washer/tool |
| 67 | boxing_food_after_dinner | house_single_floor | inside|ontop|open | inside=inside_v2:8ep:test_episode/train/val; nextto=ontop_v2:8ep:test_episode/train/val; ontop=ontop_v2:8ep:test_episode/train/val; open=open_v2:8ep:test_episode/train/val; touching=ontop_v2:8ep:test_episode/train/val; under=ontop_v2:8ep:test_episode/train/val |  |
| 68 | cleaning_up_branches_and_twigs | house_double_floor_lower | inside|ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 69 | vacuuming_floors | house_double_floor_upper | covered | - |  |
| 70 | thawing_frozen_food | house_double_floor_lower | inside|ontop|open|toggled_on|frozen | inside=inside_v2:8ep:test_episode/train/val; nextto=ontop_v2:8ep:test_episode/train/val; ontop=ontop_v2:8ep:test_episode/train/val; open=open_v2:8ep:test_episode/train/val; toggled_on=toggled_v1:6ep:test_episode/train/val; touching=ontop_v2:8ep:test_episode/train/val; under=ontop_v2:8ep:test_episode/train/val |  |
| 71 | clean_your_rusty_garden_tools | house_single_floor | inside|open|covered | - | OPEN excluded: target category not handled (oven/washer/tool |
| 72 | cook_a_frozen_pie | restaurant_diner | ontop|cooked | open=open_v2:6ep:test_episode/train/val |  |
| 73 | organizing_school_stuff | house_single_floor | inside|ontop | - |  |
| 74 | carrying_out_garden_furniture | house_single_floor | ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 75 | put_together_a_basic_pruning_kit | house_double_floor_lower | inside|ontop|open | - | OPEN excluded: target category not handled (oven/washer/tool |
| 76 | dispose_of_glass | hotel_suite_large | inside | - |  |
| 77 | installing_a_modem | Rs_int | ontop|nextto|toggled_on | toggled_on=toggled_v1:6ep:test_episode/train/val |  |
| 78 | make_cabinet_doors | Rs_int | attached | - |  |
| 79 | polishing_shoes | hotel_suite_large | ontop|nextto|covered | - |  |
| 80 | clean_up_broken_glass | restaurant_diner | inside | - |  |
| 81 | packing_meal_for_delivery | restaurant_diner | inside|ontop | - |  |
| 82 | store_batteries | Rs_int | inside | open=open_v2:6ep:test_heldout_task |  |
| 83 | store_honey | Rs_int | inside | open=open_v2:6ep:test_heldout_task |  |
| 84 | tidying_bathroom | hotel_suite_large | inside|ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 85 | putting_dirty_dishes_in_sink | restaurant_diner | inside | inside=inside_v2:4ep:test_heldout_task; nextto=ontop_v2:4ep:test_heldout_task; ontop=ontop_v2:4ep:test_heldout_task; touching=ontop_v2:4ep:test_heldout_task; under=ontop_v2:4ep:test_heldout_task | OPEN excluded: target category not handled (oven/washer/tool |
| 86 | make_gift_bags_for_baby_showers | Rs_int | inside|ontop | open=open_v2:6ep:test_heldout_task |  |
| 87 | collecting_aluminum_cans | hotel_suite_large | inside | - |  |
| 88 | rearrange_your_room | hotel_suite_large | ontop | - |  |
| 89 | installing_a_fax_machine | office_cubicles_right | ontop|toggled_on | toggled_on=toggled_v1:6ep:test_heldout_task |  |
| 90 | composting_waste | Rs_int | inside | - |  |
| 91 | store_produce | restaurant_diner | inside | inside=inside_v2:8ep:test_episode/train/val; open=open_v2:8ep:test_episode/train/val |  |
| 92 | installing_a_scanner | office_cubicles_right | nextto|toggled_on | - |  |
| 93 | clean_a_keyboard | office_cubicles_right | covered | - |  |
| 94 | dispose_of_batteries | office_cubicles_right | inside|ontop | - | OPEN excluded: target category not handled (oven/washer/tool |
| 95 | cook_brussels_sprouts | restaurant_diner | inside|open|real|cooked | open=open_v2:6ep:test_episode/train/val |  |
| 96 | cook_broccolini | restaurant_diner | ontop|cooked | - |  |
| 97 | setup_a_bar_for_a_cocktail_party | restaurant_diner | inside|ontop|nextto | - |  |
| 98 | laying_tile_floors | office_cubicles_right | ontop|nextto | - | OPEN excluded: target category not handled (oven/washer/tool |
| 99 | sorting_books_on_shelf | house_double_floor_upper | inside|ontop | - |  |

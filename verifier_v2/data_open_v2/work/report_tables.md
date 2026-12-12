### Rows per task × split (label −1 / 0 / 1)

| task | name | scene | new | train | val | test_episode | heldout | target models |
|---|---|---|---|---|---|---|---|---|
| 2 | putting_away_Halloween_decorations | house_double_floor_lower | old | 70/6935/4196 | 5/766/807 | 6/1372/626 | – | rhdbzv |
| 3 | cleaning_up_plates_and_food | house_double_floor_lower | new | 20/2855/1878 | 7/727/356 | 8/1482/928 | – | petcxr |
| 8 | rearranging_kitchen_furniture | house_double_floor_lower | old | 58/4006/3748 | 16/573/625 | 16/2629/1692 | – | tynnnw |
| 11 | putting_dishes_away_after_cleaning | house_single_floor | old | – | – | – | 65/18604/5044 | lkxmne |
| 12 | preparing_lunch_box | house_single_floor | new | 31/5511/712 | 12/1261/405 | 4/1324/206 | – | dszchb |
| 17 | bringing_water | house_single_floor | new | 31/4245/1819 | 21/1374/546 | 9/1013/381 | – | dszchb |
| 24 | storing_food | house_single_floor | new | 19/11359/5454 | 5/2698/1231 | 5/2650/1205 | – | fancyy |
| 25 | clearing_food_from_table_into_fridge | house_double_floor_lower | old | 44/10620/2495 | 13/1297/294 | 9/1833/380 | – | petcxr |
| 40 | make_microwave_popcorn | house_double_floor_lower | new | 15/2523/794 | 2/646/177 | 3/784/221 | – | hjjxmi |
| 41 | cook_cabbage | house_single_floor | new | 37/11296/1543 | 13/3275/472 | 14/2797/387 | – | dszchb |
| 43 | slicing_vegetables | house_single_floor | new | 39/10960/3285 | 5/3125/932 | 4/2931/814 | – | dszchb |
| 45 | cook_hot_dogs | house_single_floor | new | 93/6947/2401 | 19/1802/686 | 24/1783/640 | – | abzvij,dszchb |
| 46 | cook_bacon | house_single_floor | new | 34/6594/1298 | 9/1876/387 | 12/1811/326 | – | dszchb |
| 47 | freeze_pies | house_single_floor | new | 172/9885/3750 | 23/1789/658 | 37/2281/942 | – | dszchb,gjeoer |
| 48 | canning_food | house_single_floor | new | 123/12619/3262 | 60/3185/754 | 37/4019/1101 | – | dszchb,fancyy |
| 49 | make_pizza | house_double_floor_lower | new | 41/7108/1729 | 21/2289/671 | 6/1641/301 | – | petcxr |
| 50 | freeze_fruit | house_single_floor | new | 82/13077/3672 | 13/1571/616 | 8/1280/542 | – | dszchb,gjeoer |
| 51 | cook_a_brisket | house_double_floor_lower | new | 30/2700/1233 | 12/715/326 | 6/987/316 | – | petcxr |
| 62 | halve_an_egg | house_single_floor | new | 44/8788/1182 | 8/1601/194 | 6/1168/179 | – | dszchb |
| 64 | setting_the_table | house_single_floor | new | 35/12241/1197 | 7/2512/285 | 4/2385/212 | – | dszchb |
| 67 | boxing_food_after_dinner | house_single_floor | old | 79/6775/2091 | 14/965/377 | 13/1130/369 | – | dszchb,rkgjer |
| 70 | thawing_frozen_food | house_double_floor_lower | old | 165/6154/3994 | 9/1026/582 | 9/1297/860 | – | hjjxmi,petcxr |
| 72 | cook_a_frozen_pie | restaurant_diner | new | 133/2974/1448 | 27/729/409 | 7/610/331 | – | jtqazu |
| 82 | store_batteries | Rs_int | new | – | – | – | 18/10192/1213 | bamfsz,jhymlr |
| 83 | store_honey | Rs_int | new | – | – | – | 23/11746/462 | slgzfc |
| 86 | make_gift_bags_for_baby_showers | Rs_int | new | – | – | – | 28/5539/1750 | jhymlr |
| 91 | store_produce | restaurant_diner | new | 123/3617/1954 | 89/1039/422 | 10/838/491 | – | jtqazu |
| 95 | cook_brussels_sprouts | restaurant_diner | new | 98/2661/874 | 18/570/251 | 11/843/231 | – | jtqazu |

### Rows per scene × split × label

| scene | split | −1 | 0 | 1 |
|---|---|---:|---:|---:|
| Rs_int | test_heldout_task | 69 | 27477 | 3425 |
| house_double_floor_lower | test_episode | 63 | 12025 | 5324 |
| house_double_floor_lower | train | 443 | 42901 | 20067 |
| house_double_floor_lower | val | 85 | 8039 | 3838 |
| house_single_floor | test_episode | 177 | 26572 | 7304 |
| house_single_floor | test_heldout_task | 65 | 18604 | 5044 |
| house_single_floor | train | 819 | 120297 | 31666 |
| house_single_floor | val | 209 | 27034 | 7543 |
| restaurant_diner | test_episode | 28 | 2291 | 1053 |
| restaurant_diner | train | 354 | 9252 | 4276 |
| restaurant_diner | val | 134 | 2338 | 1082 |

### Rows per split × label

| split | −1 | 0 | 1 | all | clean (flags=="") |
|---|---:|---:|---:|---:|---:|
| test_episode | 268 | 40888 | 13681 | 54837 | 15688 |
| test_heldout_task | 134 | 46081 | 8469 | 54684 | 23046 |
| train | 1616 | 172450 | 56009 | 230075 | 63045 |
| val | 428 | 37411 | 12463 | 50302 | 12251 |
| all | 2446 | 296830 | 90622 | 389898 | 114030 |

### Target models (role=target) × scene, with episodes

| model | category | scenes | tasks | split(s) |
|---|---|---|---|---|
| abzvij | microwave | house_single_floor | 45 | test_episode,train,val |
| bamfsz | bottom_cabinet | Rs_int | 82 | test_heldout_task |
| dszchb | fridge | house_single_floor | 12,17,41,43,45,46,47,48,50,62,64,67 | test_episode,train,val |
| fancyy | bottom_cabinet | house_single_floor | 24,48 | test_episode,train,val |
| gjeoer | bottom_cabinet_no_top | house_single_floor | 47,50 | test_episode,train,val |
| hjjxmi | microwave | house_double_floor_lower | 40,70 | test_episode,train,val |
| jhymlr | bottom_cabinet | Rs_int | 82,86 | test_heldout_task |
| jtqazu | fridge | restaurant_diner | 72,91,95 | test_episode,train,val |
| lkxmne | top_cabinet | house_single_floor | 11 | test_heldout_task |
| petcxr | fridge | house_double_floor_lower | 3,25,49,51,70 | test_episode,train,val |
| rhdbzv | bottom_cabinet | house_double_floor_lower | 2 | test_episode,train,val |
| rkgjer | bottom_cabinet_no_top | house_single_floor | 67 | test_episode,train,val |
| slgzfc | bottom_cabinet | Rs_int | 83 | test_heldout_task |
| tynnnw | top_cabinet | house_double_floor_lower | 8 | test_episode,train,val |

### Flag counts (new rows only)

|                       |   count |
|:----------------------|--------:|
| crop_clipped          |  184258 |
| near_occluder         |   40244 |
| partly_occluded       |   23293 |
| near_threshold        |    2302 |
| near_threshold_strict |    1836 |
| limit_sensitive       |    1836 |
| transition_window     |    1241 |
| offset_ambiguous      |     427 |

new rows: 295145  near_occluder rows by label: {0: 35955, 1: 4247, -1: 42}
episodes new: 138  all: 188

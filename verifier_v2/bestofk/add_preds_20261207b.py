import json, sys, shutil
p = sys.argv[1]
d = json.load(open(p))
def ins(pairs): return pairs
new = {
 "collecting_childrens_toys": {"unary": {}, "binary": {"inside": [[f"{o}_*", "bookcase.n.01_*"] for o in ("die.n.01","teddy.n.01","board_game.n.01","train_set.n.01")]},
     "pose_objects": ["bookcase.n.01_*","die.n.01_*","teddy.n.01_*","board_game.n.01_*","train_set.n.01_*"]},
 "storing_food": {"unary": {}, "binary": {"inside": [[f"{o}_*", "cabinet.n.01_*"] for o in ("box__of__oatmeal.n.01","bag__of__chips.n.01","bottle__of__olive_oil.n.01","jar__of__sugar.n.01")]},
     "pose_objects": ["cabinet.n.01_*","box__of__oatmeal.n.01_*","bag__of__chips.n.01_*","bottle__of__olive_oil.n.01_*","jar__of__sugar.n.01_*"]},
 "sorting_vegetables": {"unary": {}, "binary": {"inside": [[f"{o}_*", "mixing_bowl.n.01_*"] for o in ("bok_choy.n.02","vidalia_onion.n.01","leek.n.02","broccoli.n.02","sweet_corn.n.02")]},
     "pose_objects": ["mixing_bowl.n.01_*","bok_choy.n.02_*","vidalia_onion.n.01_*","leek.n.02_*","broccoli.n.02_*","sweet_corn.n.02_*"]},
 "assembling_gift_baskets": {"unary": {}, "binary": {"inside": [[f"{o}_*", "wicker_basket.n.01_*"] for o in ("candle.n.01","swiss_cheese.n.01","butter_cookie.n.01","bow.n.08")]},
     "pose_objects": ["wicker_basket.n.01_*","candle.n.01_*","swiss_cheese.n.01_*","butter_cookie.n.01_*","bow.n.08_*"]},
 "carrying_in_groceries": {"unary": {"open": ["car.n.01_1","electric_refrigerator.n.01_*"]},
     "binary": {"inside": [["beefsteak_tomato.n.01_1","electric_refrigerator.n.01_*"],["carton__of__milk.n.01_1","electric_refrigerator.n.01_*"]]},
     "pose_objects": ["electric_refrigerator.n.01_*","car.n.01_1","beefsteak_tomato.n.01_1","carton__of__milk.n.01_1"]},
 "loading_the_car": {"unary": {"open": ["car.n.01_1"]},
     "binary": {"inside": [["container.n.01_1","car.n.01_1"],["digital_camera.n.01_1","container.n.01_1"],["tennis_racket.n.01_1","car.n.01_1"]]},
     "pose_objects": ["car.n.01_1","container.n.01_1","digital_camera.n.01_1","tennis_racket.n.01_1"]},
 "can_meat": {"unary": {"open": ["hinged_jar.n.01_*","cabinet.n.01_1"]},
     "binary": {"inside": [["hinged_jar.n.01_*","cabinet.n.01_1"],["bratwurst.n.01_*","hinged_jar.n.01_*"]]},
     "pose_objects": ["cabinet.n.01_1","hinged_jar.n.01_*","bratwurst.n.01_*"]},
 "rearranging_kitchen_furniture": {"unary": {"open": ["cabinet.n.01_*"]},
     "binary": {"inside": [[o, "cabinet.n.01_*"] for o in ("toaster.n.02_1","food_processor.n.01_1","french_press.n.01_1")]},
     "pose_objects": ["cabinet.n.01_*","toaster.n.02_1","food_processor.n.01_1","french_press.n.01_1"]},
}
# putting_dishes_away_after_cleaning exists but logs no plate poses; add them (additive)
pd_ = d["putting_dishes_away_after_cleaning"]
if "plate.n.04_*" not in pd_["pose_objects"]:
    pd_["pose_objects"].append("plate.n.04_*")
for k, v in new.items():
    assert k not in d, k
    d[k] = v
json.dump(d, open(p, "w"), indent=1)
open(p, "a").write("\n")
print("ok", len(d))

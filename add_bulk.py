import csv
from pathlib import Path

csv_path = Path("g:/Horeca Digital Catalog/catalog.csv")

new_items_raw = """
Orid Rounds.png	https://drive.google.com/file/d/1y5z-6sNOyFg8r_0VC4lz485aW4TdW2bo/view?usp=drivesdk	
SRI Ramdev Atta.png	https://drive.google.com/file/d/1L5MG5SLOYCJamhqc_-fl6aA5e7A_Db8W/view?usp=drivesdk	
8 to 8 Sauce.png	https://drive.google.com/file/d/1MVB0ny-SmLefMG_yrABkWjjBfgTytjHp/view?usp=drivesdk	
GC Culiary Sauce.png	https://drive.google.com/file/d/1tfrEEHbsqusw9Gu4OqqCm2pYuw8tUm2d/view?usp=drivesdk	
Trust Sugar Sachet.png	https://drive.google.com/file/d/1wayJTQWeJI66lDxc01QoGMqkD5zUOHxm/view?usp=drivesdk	
Black Pepper Powder.png	https://drive.google.com/file/d/1hmsF9DDQ1sz6W0MWOjkr3olgaH3L7PTB/view?usp=drivesdk	
Baking Powder.png	https://drive.google.com/file/d/1ZkUFEf7mlXddmM5itbtSex1YoJQ6hNxT/view?usp=drivesdk	
Panch Phoran.png	https://drive.google.com/file/d/1lGwxxBwGfFn6ojXtzobAEwNfZ2J4Ziw_/view?usp=drivesdk	
Shahi Jeera.png	https://drive.google.com/file/d/1p2kOJCVdW3HpB4cUv9wBfqVZzEVYrbxu/view?usp=drivesdk	
Flex Seed.png	https://drive.google.com/file/d/19Lquhr-M1XPuLAIMKfPcyexq4eTQ8H0e/view?usp=drivesdk	
Black Mustard Seed.png	https://drive.google.com/file/d/19EKJCR76QjBPvaik1Gpy9H0d9KSJCMi1/view?usp=drivesdk	
Red Chilli Flakes.png	https://drive.google.com/file/d/1XhpYVkYSs320p5NnSM7bvr1yy9CimYl4/view?usp=drivesdk	
Premium Magaj.png	https://drive.google.com/file/d/1DVX-IbP7Wi_Fr7NHnMT1X_vq5VUipZL7/view?usp=drivesdk	
Basmati Rice 30kg.png	https://drive.google.com/file/d/1IPtX8aKFtTheq67pxW13RzRiWIIz-Pvx/view?usp=drivesdk	
Hoisin Sauce 240g.png	https://drive.google.com/file/d/1UFpR3MsS9KoPcy2HB2tqWeFMhG7wiB2Y/view?usp=drivesdk	
Jawari Atta.png	https://drive.google.com/file/d/1SKX18_Xa9O9eUuO7xwDrPMl4prpJm9TQ/view?usp=drivesdk	
Kohinoor XXXL.png	https://drive.google.com/file/d/1Lr5_TaU51G_oYtx86BU5qpr5Ek1D83Bc/view?usp=drivesdk	
Gold Drop Oil Tin 15L.png	https://drive.google.com/file/d/1RQ1rOshPeiY8OkEzRJMXpAjuOvPYeVbf/view?usp=drivesdk	
Coco Mix Powder.png	https://drive.google.com/file/d/1v3Qq_uOBLnRkBYmFshmJT841a7EXkdkT/view?usp=drivesdk	
Durga Ghee.png	https://drive.google.com/file/d/1VXJ6QtS9bNRXh_mSAbmx-aJ6ZDLy5ocR/view?usp=drivesdk	
Cling Flim 300mts.png	https://drive.google.com/file/d/1UpYDTUY-Ec6kj6R7LfwsLet130TPulZe/view?usp=drivesdk	
Soya Bari.png	https://drive.google.com/file/d/1QyZLkfalBo1WyHLqMdvN0GH1zcIre3kS/view?usp=drivesdk	
Straberry Crush.png	https://drive.google.com/file/d/1nbP98k8qEbQqOVMZr3L5FHhn8rdkb9xe/view?usp=drivesdk	
Potato 2D.png	https://drive.google.com/file/d/1H67JLV_MscJdgfH0IzAVlLmnZVKroAbM/view?usp=drivesdk	
VaraLaxmi Sabudana.png	https://drive.google.com/file/d/1ODqyOVQEDaBR5cyviZFm1fF0L1KdrLpU/view?usp=drivesdk	
Sri Lal Mirch Powder.png	https://drive.google.com/file/d/1L3jshpFsifeAkbsCJ7-QXLlqWtXOY6gK/view?usp=drivesdk	
3 Mango Chilli Powder.png	https://drive.google.com/file/d/1HZRp7cJ4q2jSkNCZxMdfo7DHQkY4kE1q/view?usp=drivesdk	
Corn Floor.png	https://drive.google.com/file/d/1M6KejhX22O_gjOj3q4I6BgNCf7T9nejh/view?usp=drivesdk	
Everest Gram Masala.png	https://drive.google.com/file/d/1Dw1aPkRoVTJyo7TrKKq7iQLRbIM6uhqs/view?usp=drivesdk	
Everest Meat Masala.png	https://drive.google.com/file/d/1G_c0k99Kn_6VXwodrWyX2qSdqW9cJFr8/view?usp=drivesdk	
GC Whole Peeled Tomato Sauce.png	https://drive.google.com/file/d/1fhWH3jaxwRtbZb5SJFg5-Kzu2LrNBQmy/view?usp=drivesdk	
Puro Healthy Salt.png	https://drive.google.com/file/d/1V5UjbWSCP4zlqxeurhyoRC5Qt-5wIGtv/view?usp=drivesdk	
Super Gram Masala Aachi.png	https://drive.google.com/file/d/1LMzE5EErejMm6i16utZlqYiKSclqtBr-/view?usp=drivesdk	
MDH Sonth Powder.png	https://drive.google.com/file/d/1IL458X9Ej7kI1Omv9bQvkyEWN3YF4mQ_/view?usp=drivesdk	
Tandoori Chicken Masala.png	https://drive.google.com/file/d/1iYMn2sXX4O8p7csgriRYheYawe1Cvf4f/view?usp=drivesdk	
GC Button Mashroom.png	https://drive.google.com/file/d/1L58SBq1jNAsG5VIfmN4FH__9is5MbHrZ/view?usp=drivesdk	
GC Sweet Corn.png	https://drive.google.com/file/d/1TOg_5kb1yWUoonGc6wxBvfnlgvMJSSsT/view?usp=drivesdk	
Hoisin Sauce 2.27kg.png	https://drive.google.com/file/d/1XsgiL3WW7q405ne7S1RJUrYqzivaMdV_/view?usp=drivesdk	
GC Sweet Corn Cream.png	https://drive.google.com/file/d/19-Wf8_8rfq8IXxxU8lrLlP045ZUPsvnh/view?usp=drivesdk	
Tomato Puree.png	https://drive.google.com/file/d/15kgt3NqvWzNpBTJLeIoGFB7jMs8tcvhx/view?usp=drivesdk	
GC Baked Bins Sauce.png	https://drive.google.com/file/d/1QZKTbwmj8Pc5CkdfbBnuCybHtbsu258I/view?usp=drivesdk	
Fecan Nuts.png	https://drive.google.com/file/d/1bFFKqX5GwNYZ7UrSX14a4ACEeL-f3uFb/view?usp=drivesdk	
Dry Figs.png	https://drive.google.com/file/d/1cF2muHK71_tMBnm3ZKwg2499cqBG5zLs/view?usp=drivesdk	
Methi Powder.png	https://drive.google.com/file/d/1P_uZ-2pSbDRgXKVAcOZ4dBqMuHvmuqox/view?usp=drivesdk	
Chocos No 1.png	https://drive.google.com/file/d/1IkhCmowyQhED-T9wIF_kgVtifQadcX5d/view?usp=drivesdk	
Chaat Masala Tata.png	https://drive.google.com/file/d/1baadbzpE9f9uun3ajI3OchTYeTu4PFBA/view?usp=drivesdk	
Muglay Metha Athar.png	https://drive.google.com/file/d/1oAzY15vtOazjZM61mI2HboTu_T2mrH2Z/view?usp=drivesdk	
Walnuts Kernels.png	https://drive.google.com/file/d/10KB-J5ok4mfjfSL7NfecYPZFVVj8-4Is/view?usp=drivesdk	
Almonds California.png	https://drive.google.com/file/d/1PHY5nyYWlTzBUL0jrib1JrvMrTBS8Au7/view?usp=drivesdk	
Khatta Metha.png	https://drive.google.com/file/d/1JOJJUGXyW6jWm2qkArsOCTBrnveDRX90/view?usp=drivesdk	
Sweet Chilli Sauce.png	https://drive.google.com/file/d/1SbeXQQv5O9deH63UDpsdV_b9Kniby9DJ/view?usp=drivesdk	
Synthetic Vinegar.png	https://drive.google.com/file/d/14iSdEzY-eVDtzt4COOXACFjia7nKpQNM/view?usp=drivesdk	
Swastic Vinegar.png	https://drive.google.com/file/d/1Elz32R5k0-u-7FX-VSn-oBKGtsmrC-m8/view?usp=drivesdk	
Hoisin Sauce.png	https://drive.google.com/file/d/12WPjny5LcUFfC2wmLi14YxGGMLhdqTRg/view?usp=drivesdk	
Dark Soya Sauce.png	https://drive.google.com/file/d/15kjSegusdL7wTOjtt1zbX54m8Z_X5qtD/view?usp=drivesdk	
French Fries 6mm.png	https://drive.google.com/file/d/1b3osFUN0qbTbPYhT2MZ44G2n0ydESm7x/view?usp=drivesdk	
Idly Rava.png	https://drive.google.com/file/d/1JRz3vpburXhnJ58Yl8poGlluotpIfvgg/view?usp=drivesdk	
Kewal Spices.png	https://drive.google.com/file/d/1MFEj68SvWgZ5raW5U8fM8JbroS-bZ4cs/view?usp=drivesdk	
Amchur Powder.png	https://drive.google.com/file/d/1JU1NvhZAOTbW9C7YJsG3mfcLF5h9LM92/view?usp=drivesdk	
Nacho Chips.png	https://drive.google.com/file/d/17J0fYVE-bNfCZ5wEopZR8R7FY2hj_jiL/view?usp=drivesdk	
Chicken Biryani Masala.png	https://drive.google.com/file/d/1Yel3v0BiwkgtffduP8sxmVqiTjYrAMYH/view?usp=drivesdk	
Curry Powder.png	https://drive.google.com/file/d/14u9So4kjdyUdrm8WJ_W9-MjvDsJSc77k/view?usp=drivesdk	
Dhaniya Powder.png	https://drive.google.com/file/d/1grsdG9rxYLzamSaOXxDKDQjI31u1Eduf/view?usp=drivesdk	
Lal Mirch Powder.png	https://drive.google.com/file/d/1gTPg0WyTjSCRfneXRLtYZbjavkrtqSh_/view?usp=drivesdk	
Tea Masala.png	https://drive.google.com/file/d/134HCtfNRt6fvqedRMp_azZVgn2_UAnIN/view?usp=drivesdk	
Green Chilli Sauce.png	https://drive.google.com/file/d/1s15U4fMewU0Zc51STQHyd_gauCHiFSas/view?usp=drivesdk	
Premium Coconut Powder.png	https://drive.google.com/file/d/1Bqzlpsex4yIH2A6GELtQPJFd651CslvA/view?usp=drivesdk	
Red Vine Vinegar.png	https://drive.google.com/file/d/1ELxNRUeGA4PdobFZc6nOSM9oEctvdkt7/view?usp=drivesdk	
Fish Sauce.png	https://drive.google.com/file/d/15hbwA8NuYgYhpTopH3p9kzFFGihSSAhK/view?usp=drivesdk	
Premium Tata Tea.png	https://drive.google.com/file/d/1qlKTZqFwWViEnwUtInsWZrPqNTSmspq5/view?usp=drivesdk	
Dry Dates.png	https://drive.google.com/file/d/1GH2JCwMmu0iDqBf6SynoyEbGQulB7btX/view?usp=drivesdk	
Reeta SouapNuts.png	https://drive.google.com/file/d/1x3DMaskpuQ7xUKVa7VmmBJEWfdZPnKcW/view?usp=drivesdk	
Chinnamon Stick Dalchini.png	https://drive.google.com/file/d/1INGXMzBMdwafVMvkHJsB90Sv9J3XjUFg/view?usp=drivesdk	
Nuts & Seeds Crunch.png	https://drive.google.com/file/d/1lDrXQJ6UlMAh6YHiaD93HvLxXRpDh8M3/view?usp=drivesdk	
Rush Elaichi.png	https://drive.google.com/file/d/1KmOqcJuID31O2BqG28XsmPUBy0K_1_VN/view?usp=drivesdk	
Bru Green Label.png	https://drive.google.com/file/d/17IQUppk6YpXFyLOPc_odw13QcTijJo5c/view?usp=drivesdk	
Iff Mango fLAVOUR.png	https://drive.google.com/file/d/1eIm7PQm2gnEc44hicgMQ6yFYQBd84O_f/view?usp=drivesdk	
Pakrika Pow.png	https://drive.google.com/file/d/1D1I7yT_8dbGfTPJl1wswy9vWU7bwpuay/view?usp=drivesdk	
Sugar Sachets.png	https://drive.google.com/file/d/1ijTkA9MNjmCvok2IYvcHnh2uCZbvgIpy/view?usp=drivesdk	
Grb Ghee.png	https://drive.google.com/file/d/19mJ9a8VXawZPcaCMUl13rayESFqdMf0R/view?usp=drivesdk	
Sweet Corn.png	https://drive.google.com/file/d/1Ctz9lG_G73N9vPxRY23_XXK02JEec7j1/view?usp=drivesdk	
Bansal Soya.png	https://drive.google.com/file/d/1GM1bjJzWvyNihmb5sR425fPfmoNGiJvy/view?usp=drivesdk	
Kings Mustard Oil.png	https://drive.google.com/file/d/1BeUMuqZ0NXnOyyyhrSJDanW08ETMRKP5/view?usp=drivesdk	
Del Monte Tomato Ketcheup.png	https://drive.google.com/file/d/1mpPnsJEiSApnUUKT0igmDj_rCj0RHrPn/view?usp=drivesdk	
JIT Polish and Dal.png	https://drive.google.com/file/d/1DLVIqa49u5Qk2ant8J86cb2JrqgyoUAO/view?usp=drivesdk
"""

def get_category(name):
    name_l = name.lower()
    if any(k in name_l for k in ["sauce", "paste", "pickle", "ketchup", "puree", "vinegar", "crush"]):
        return "Sauces & Pickles"
    if any(k in name_l for k in ["powder", "masala", "seed", "phoran", "jeera", "methi", "chilli", "pepper", "dalchini", "elaichi", "sonth", "curry", "paprika"]):
        return "Spices & Masalas"
    if any(k in name_l for k in ["dal", "pulses", "gram"]):
        return "Pulses & Dals"
    if any(k in name_l for k in ["tea", "coffee", "bru"]):
        return "Tea & Coffee"
    if any(k in name_l for k in ["ghee", "oil"]):
        return "Oils & Ghee"
    if any(k in name_l for k in ["rice", "atta", "rava", "maida", "floor", "sooji", "corn"]):
        return "Rice & Flour"
    return "Others"

processed_rows = []
for line in new_items_raw.strip().split("\n"):
    parts = [p.strip() for p in line.split("\t") if p.strip()]
    if len(parts) >= 2:
        name = parts[0].replace(".png", "").strip()
        url = parts[-1].split("?")[0].strip() # Take last part as URL
        processed_rows.append([name, get_category(name), url])

with open(csv_path, "a", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(processed_rows)

print(f"Success! Added {len(processed_rows)} items.")

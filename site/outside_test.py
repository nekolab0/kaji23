"""site/outside.py の確かめ（check.yml）。実際の記録と、規則が合っているか・当てすぎていないかを見る"""
import json
from pathlib import Path
from outside import PREF_NAMES, in_other_pref, unusable

ROOT = Path(__file__).resolve().parent.parent
assert sorted(PREF_NAMES) == sorted(json.loads((ROOT / 'data/raw/areas.json').read_text(encoding='utf-8'))['prefs']), '都道府県の一覧が areas.json と違う'
for pref, town, want in [
    ('千葉県', '東京都江戸川区西瑞江', True), ('奈良県', '京都府京都その他町名', True), ('奈良県', 'の京都府京都その他町名', True),
    ('千葉県', '千葉県市川市中山', False), ('宮崎県', '阿波岐原町宮崎県運転免許センター北西', False),
    ('福岡県', '佐賀県境', True), ('宮崎県', '都北町', False), ('千葉県', '東京', False), ('奈良県', 'の', False), ('千葉県', '', False), ('千葉県', None, False)]:
    assert in_other_pref(pref, town) is want, (pref, town)
assert unusable(['茨城県', '大洗町', '過去']) and not unusable(['茨城県', '大洗町', '磯浜町'])
fires = json.loads((ROOT / 'data/raw/official_archive.json').read_text(encoding='utf-8'))['fires']
hit = [k for k, v in fires.items() if in_other_pref(v[0], v[2])]
known = {'o-v3k8g46', 'o-jnufwbh', 'o-c62rjen', 'o-hrh78nb', 'o-p935fjq', 'o-gssgnds', 'o-m7tb4f4', 'o-pgcpg4k'}
assert known & set(fires) <= set(hit), known - set(hit)
assert 'o-b-7700027dad' not in hit
print(f'outside_test: 合格（ほかの都道府県の発表 {len(hit)}件）')

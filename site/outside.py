"""消防の発表のうち、火事速の記録として使わないものを見分ける。
nation.py（ページ・件数）・build.py（移動ページ）・guides.py（統計の記事）・ops/metrics.py が使い、outside_test.py が確かめる（check.yml）。
記録（data/raw/official_archive.json）は消さない"""

PREF_NAMES = ('北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 '
              '長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 '
              '高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県').split()

# 火事ではないのに取り込まれた発表（町名の欄でわかるもの）
#  「過去」… 茨城県の出動情報ページのリンク「過去の火災・事故発生情報」を、毎日0時に13市町の火事として読んでいた（2026-11-05〜14・130件）
NOT_A_FIRE_TOWN = {'過去'}

def in_other_pref(pref, town):
    """町名の欄が、発表元と違う都道府県の名前で始まるか（隣の都府県へ応援に出た発表。例：市川市の「東京都江戸川区西瑞江」）。
    worker/src/official.js の inOtherPref と同じ規則。途中に出てくるだけのもの（「阿波岐原町宮崎県運転免許センター北西」）は当てない"""
    t = (town or '').removeprefix('の')
    return any(p != pref and t.startswith(p) for p in PREF_NAMES)

def unusable(v):
    """official_archive.json の1件 [都道府県, 市区町村, 町名, …] を、ページ・件数・統計に使わないか"""
    return v[2] in NOT_A_FIRE_TOWN or in_other_pref(v[0], v[2])

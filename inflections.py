#
# Copyright 2014, 2017 Jose Fonseca
# Copyright 2004, 2005 Choplair-network.
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
#


# See also:
# - http://en.wikipedia.org/wiki/Japanese_verb_conjugation
# - http://www.japaneseverbconjugator.com/


class InflectionError(Exception):
    pass


def _check(dict_form, pos, *suffixes):
    assert suffixes
    suffix_lens = [len(suffix) for suffix in suffixes]
    suffix_len = suffix_lens.pop()
    for l in suffix_lens:
        assert l == suffix_len

    suffix = dict_form[-suffix_len:]

    if suffix in suffixes:
        return

    msg = f"{dict_form}[{pos}] should end with {'/'.join(suffixes)}, but ends with {suffix}"

    raise InflectionError(msg)


def inflect(dict_form, pos):
    """That's here that we fully conjugate the verb from
    its dictionary form."""

    infl = {}

    if pos in ("adj-i", "adj-ix"):
        if pos == "adj-ix":
            # いい and its compounds conjugate on よ (よかった).
            _check(dict_form, pos, "いい", "良い", "よい", "好い", "善い")
            if dict_form.endswith("いい"):
                radical = dict_form[:-2] + "よ"
            else:
                radical = dict_form[:-1]
        else:
            _check(dict_form, pos, "い", "ぃ", "ー")
            radical = dict_form[:-1]

        infl["nominal"] = radical + "く"
        infl["past"] = radical + "かった"
        infl["negative"] = infl["nominal"] + "ない"
        infl["negative-polite"] = infl["nominal"] + "ありません"
        infl["participle"] = infl["nominal"] + "て"
        infl["provisional-conditional"] = radical + "ければ"
        infl["volitional"] = radical + "かろう"
        infl["noun"] = radical + "さ"

        return infl

    elif pos in ("v1", "v1-s"):
        # ichidan

        _check(dict_form, pos, "る")

        infl["nominal"] = dict_form[:-1]
        infl["past"] = infl["nominal"] + "た"
        infl["negative"] = infl["nominal"] + "ない"
        infl["participle"] = infl["nominal"] + "て"
        infl["potential"] = infl["nominal"] + "れる"
        infl["passive"] = infl["nominal"] + "られる"
        infl["causative"] = infl["nominal"] + "させる"
        infl["provisional-conditional"] = infl["nominal"] + "れば"
        infl["imperative"] = infl["nominal"] + "ろ"
        infl["volitional"] = infl["nominal"] + "よう"
        if pos == "v1-s":
            # くれる: the imperative is くれ.
            infl["imperative"] = infl["nominal"]

    elif pos == "v5r-i":
        # ある: a godan る verb whose negative is the plain adjective ない.
        # Only compounds (ことがある) get negative forms, as plain ない
        # would take over lookups of ない.
        _check(dict_form, pos, "る")
        root = dict_form[:-1]
        infl["nominal"] = root + "り"
        infl["past"] = root + "った"
        infl["participle"] = root + "って"
        infl["provisional-conditional"] = root + "れば"
        infl["volitional"] = root + "ろう"
        infl["conditional"] = infl["past"] + "ら"
        infl["polite"] = infl["nominal"] + "ます"
        infl["past-polite"] = infl["nominal"] + "ました"
        infl["negative-polite"] = infl["nominal"] + "ません"
        infl["volitional-polite"] = infl["nominal"] + "ましょう"
        if len(dict_form) > 2 and dict_form[-2:] in ("ある", "有る", "在る"):
            negative_root = dict_form[:-2]
            infl["negative"] = negative_root + "ない"
            infl["negative-past"] = negative_root + "なかった"
            infl["negative-participle"] = negative_root + "なくて"
        return infl

    elif pos in (
        "v5aru",
        "v5b",
        "v5g",
        "v5k",
        "v5k-s",
        "v5m",
        "v5n",
        "v5r",
        "v5s",
        "v5t",
        "v5u",
        "v5u-s",
    ):
        root = ""

        if pos == "v5t":
            _check(dict_form, pos, "つ")
            root = dict_form[:-1]
            infl["nominal"] = root + "ち"
            infl["past"] = root + "った"
            infl["negative"] = root + "たない"
            infl["participle"] = root + "って"
            infl["potential"] = root + "てる"
            infl["volitional"] = root + "とう"

        elif pos in ("v5k", "v5k-s"):
            _check(dict_form, pos, "く")
            root = dict_form[:-1]
            infl["nominal"] = root + "き"
            if pos == "v5k-s":
                # 行く: 行った, not 行いた
                infl["past"] = root + "った"
                infl["participle"] = root + "って"
            else:
                infl["past"] = root + "いた"
                infl["participle"] = root + "いて"
            infl["negative"] = root + "かない"
            infl["potential"] = root + "ける"
            infl["volitional"] = root + "こう"

        elif pos == "v5g":
            _check(dict_form, pos, "ぐ")
            root = dict_form[:-1]
            infl["nominal"] = root + "ぎ"
            infl["past"] = root + "いだ"
            infl["negative"] = root + "がない"
            infl["participle"] = root + "いで"
            infl["potential"] = root + "げる"
            infl["volitional"] = root + "ごう"

        elif pos == "v5s":
            _check(dict_form, pos, "す")
            root = dict_form[:-1]
            infl["nominal"] = root + "し"
            infl["past"] = infl["nominal"] + "た"
            infl["negative"] = root + "さない"
            infl["participle"] = infl["nominal"] + "て"
            infl["potential"] = root + "せる"
            infl["volitional"] = root + "そう"

        elif pos == "v5n":
            _check(dict_form, pos, "ぬ")
            root = dict_form[:-1]
            infl["nominal"] = root + "に"
            infl["past"] = root + "んだ"
            infl["negative"] = root + "なない"
            infl["participle"] = root + "んで"
            infl["potential"] = root + "ねる"
            infl["volitional"] = root + "のう"

        elif pos == "v5b":
            _check(dict_form, pos, "ぶ")
            root = dict_form[:-1]
            infl["nominal"] = root + "び"
            infl["past"] = root + "んだ"
            infl["negative"] = root + "ばない"
            infl["participle"] = root + "んで"
            infl["potential"] = root + "べる"
            infl["volitional"] = root + "ぼう"

        elif pos == "v5m":
            _check(dict_form, pos, "む")
            root = dict_form[:-1]
            infl["nominal"] = root + "み"
            infl["past"] = root + "んだ"
            infl["negative"] = root + "まない"
            infl["participle"] = root + "んで"
            infl["potential"] = root + "める"
            infl["volitional"] = root + "もう"

        elif pos in ("v5r", "v5aru"):
            _check(dict_form, pos, "る")
            root = dict_form[:-1]
            infl["nominal"] = root + "り"
            infl["past"] = root + "った"
            infl["negative"] = root + "らない"
            infl["participle"] = root + "って"
            infl["potential"] = root + "れる"
            infl["volitional"] = root + "ろう"

        elif pos in ("v5u", "v5u-s"):
            _check(dict_form, pos, "う")
            root = dict_form[:-1]
            infl["nominal"] = root + "い"
            if pos == "v5u-s":
                # 問う: 問うた, not 問った
                infl["past"] = root + "うた"
                infl["participle"] = root + "うて"
            else:
                infl["past"] = root + "った"
                infl["participle"] = root + "って"
            infl["negative"] = root + "わない"
            infl["potential"] = root + "える"
            infl["volitional"] = root + "おう"

        else:
            assert False

        _check(infl["negative"], "negative", "ない")
        infl["passive"] = infl["negative"][:-2] + "れる"
        infl["causative"] = infl["negative"][:-2] + "せる"

        _check(infl["potential"], "potential", "る")
        infl["provisional-conditional"] = infl["potential"][:-1] + "ば"
        infl["imperative"] = infl["potential"][:-1]

        if pos == "v5aru":
            # 下さる, いらっしゃる: the imperative and the polite forms use
            # an い stem (下さい, 下さいます).
            infl["imperative"] = root + "い"
            infl["polite-aru"] = root + "います"
            infl["past-polite-aru"] = root + "いました"
            infl["negative-polite-aru"] = root + "いません"

    elif pos == "vs-s":
        # 愛する: the stem merges with する, and some forms follow the
        # godan す verbs (愛さない, 愛せる, 愛そう).
        _check(dict_form, pos, "する")
        root = dict_form[:-2]
        infl["nominal"] = root + "し"
        infl["past"] = root + "した"
        infl["negative"] = root + "さない"
        infl["negative-shi"] = root + "しない"
        infl["participle"] = root + "して"
        infl["potential"] = root + "せる"
        infl["passive"] = root + "される"
        infl["causative"] = root + "させる"
        infl["provisional-conditional"] = root + "すれば"
        infl["imperative"] = root + "せよ"
        infl["imperative-shiro"] = root + "しろ"
        infl["volitional"] = root + "そう"
        infl["volitional-shiyou"] = root + "しよう"

    elif pos == "vz":
        # 演ずる: conjugates like an ichidan verb on じ (演じる).
        _check(dict_form, pos, "ずる")
        root = dict_form[:-2]
        infl["nominal"] = root + "じ"
        infl["past"] = root + "じた"
        infl["negative"] = root + "じない"
        infl["participle"] = root + "じて"
        infl["potential"] = root + "じられる"
        infl["causative"] = root + "じさせる"
        infl["provisional-conditional"] = root + "ずれば"
        infl["imperative"] = root + "じろ"
        infl["imperative-zeyo"] = root + "ぜよ"
        infl["volitional"] = root + "じよう"

    elif pos == "vs-i":
        # suru

        _check(dict_form, pos, "為る", "する")

        if dict_form[-2] == "す":
            root = dict_form[:-2]
            infl["nominal"] = root + "し"
            infl["potential"] = root + "できる"
            infl["passive"] = root + "される"
            infl["causative"] = root + "させる"
            infl["provisional-conditional"] = root + "すれば"
            infl["imperative"] = root + "しろ"
            infl["volitional"] = root + "しよう"
        else:
            infl["nominal"] = dict_form[:-1]

        infl["past"] = infl["nominal"] + "た"
        infl["negative"] = infl["nominal"] + "ない"
        infl["participle"] = infl["nominal"] + "て"

    elif pos == "vk":
        # kuru

        _check(dict_form, pos, "来る", "來る", "くる")

        u_form = dict_form[:-1]
        if dict_form[-2] == "く":
            i_form = dict_form[:-2] + "き"
            o_form = dict_form[:-2] + "こ"
        else:
            i_form = dict_form[:-1]
            o_form = dict_form[:-1]

        infl["nominal"] = i_form
        infl["past"] = i_form + "た"
        infl["negative"] = o_form + "ない"
        infl["participle"] = i_form + "て"
        infl["potential"] = o_form + "れる"
        infl["passive"] = o_form + "られる"
        infl["causative"] = o_form + "させる"
        infl["provisional-conditional"] = u_form + "れば"
        infl["imperative"] = o_form + "い"
        infl["volitional"] = o_form + "よう"

    else:
        return infl

    nai_form = infl["negative"]
    assert nai_form[-2:] == "ない"
    infl["negative-nominal"] = nai_form[:-2] + "なく"
    infl["negative-past"] = nai_form[:-2] + "なかった"
    infl["negative-participle"] = nai_form[:-2] + "ないで"
    infl["negative-provisional-conditional"] = nai_form[:-2] + "なければ"
    infl["negative-provisional-conditional-colloquial"] = nai_form[:-2] + "なきゃ"

    infl["conditional"] = infl["past"] + "ら"

    infl["wish"] = infl["nominal"] + "たい"
    infl["wish-past"] = infl["nominal"] + "たかった"
    infl["wish-nominal"] = infl["nominal"] + "たく"

    infl["polite"] = infl["nominal"] + "ます"
    infl["past-polite"] = infl["nominal"] + "ました"
    infl["negative-polite"] = infl["nominal"] + "ません"
    infl["volitional-polite"] = infl["nominal"] + "ましょう"

    return infl

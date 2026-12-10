# -*- coding: utf-8 -*-
# Copyright (c) 2003, Taro Ogawa.  All Rights Reserved.
# Copyright (c) 2013, Savoir-faire Linux inc.  All Rights Reserved.

# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# Lesser General Public License for more details.
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
# MA 02110-1301 USA

from __future__ import unicode_literals

from unittest import TestCase

from num2words import CONVERTER_CLASSES, num2words

# Expected forms follow Euskaltzaindia's norm 7 "Zenbakien idazkeraz" (1994)
# and norm 203 "EBO (VI). Zenbakizko adierazpenak" (2025); cases taken from a
# norm's own examples are marked with it.
TEST_CASES_CARDINAL = (
    (0, "zero"),
    (1, "bat"),
    (2, "bi"),
    (5, "bost"),
    (10, "hamar"),
    (11, "hamaika"),
    (15, "hamabost"),
    (18, "hemezortzi"),
    (19, "hemeretzi"),
    (20, "hogei"),
    (21, "hogeita bat"),
    (25, "hogeita bost"),  # norm 203
    (30, "hogeita hamar"),  # norm 7
    (38, "hogeita hemezortzi"),
    (40, "berrogei"),
    (50, "berrogeita hamar"),
    (60, "hirurogei"),
    (64, "hirurogeita lau"),
    (80, "laurogei"),
    (97, "laurogeita hamazazpi"),
    (99, "laurogeita hemeretzi"),
    (100, "ehun"),
    (101, "ehun eta bat"),  # norm 203
    (225, "berrehun eta hogeita bost"),  # norm 203
    (579, "bostehun eta hirurogeita hemeretzi"),
    (999, "bederatziehun eta laurogeita hemeretzi"),
    (1000, "mila"),
    (1001, "mila eta bat"),  # norm 203
    (1100, "mila eta ehun"),  # norm 203
    (1107, "mila ehun eta zazpi"),  # norm 203
    (1200, "mila eta berrehun"),  # norm 7
    (1202, "mila berrehun eta bi"),  # norm 7
    (1984, "mila bederatziehun eta laurogeita lau"),  # norm 7
    (2026, "bi mila eta hogeita sei"),
    (21000, "hogeita bat mila"),
    (101000, "ehun eta bat mila"),
    (1000000, "milioi bat"),
    (1000001, "milioi bat eta bat"),
    (1200300, "milioi bat berrehun mila eta hirurehun"),
    (2700000, "bi milioi eta zazpiehun mila"),  # norm 203
    (500000000, "bostehun milioi"),  # norm 203
    (1000000000, "mila milioi"),
    (206795000000,
     "berrehun eta sei mila zazpiehun eta laurogeita hamabost milioi"),
    (10 ** 12, "bilioi bat"),
    (10 ** 18, "trilioi bat"),
    (-1, "minus bat"),
    (-15, "minus hamabost"),  # norm 203
    # Decimal digits are read one by one, as elsewhere in num2words
    (0.5, "zero koma bost"),  # norm 203
    (24.5, "hogeita lau koma bost"),  # norm 203
    (3.25, "hiru koma bi bost"),
    (0.01, "zero koma zero bat"),
    (-0.5, "minus zero koma bost"),
    (-17.42, "minus hamazazpi koma lau bi"),
)

# Alternative forms the norms list in parentheses
TEST_CASES_CARDINAL_OPTIONS = (
    (5, {'bortz': True}, "bortz"),
    (15, {'bortz': True}, "hamabortz"),
    (500, {'bortz': True}, "bortzehun"),
    (5005, {'bortz': True}, "bortz mila eta bortz"),
    (5.5, {'bortz': True}, "bortz koma bortz"),
    (18, {'hamazortzi': True}, "hamazortzi"),
    (38, {'hamazortzi': True}, "hogeita hamazortzi"),
    (60, {'hiruretan_hogei': True}, "hiruretan hogei"),
    (61, {'hiruretan_hogei': True}, "hiruretan hogeita bat"),  # norm 7
    (80, {'hiruretan_hogei': True}, "lauretan hogei"),
    (99, {'hiruretan_hogei': True}, "lauretan hogeita hemeretzi"),
    (95, {'bortz': True, 'hiruretan_hogei': True},
     "lauretan hogeita hamabortz"),
)

TEST_CASES_ORDINAL = (
    (1, "lehen"),
    (2, "bigarren"),
    (3, "hirugarren"),  # norm 203
    (5, "bosgarren"),  # norm 203
    (10, "hamargarren"),  # norm 203
    (15, "hamabosgarren"),  # norm 203
    (20, "hogeigarren"),
    (21, "hogeita batgarren"),  # norm 203
    (25, "hogeita bosgarren"),
    (100, "ehungarren"),  # norm 203
    (101, "ehun eta batgarren"),  # norm 203
    (1000, "milagarren"),  # norm 203
    (1001, "mila eta batgarren"),  # norm 203
    (1000000, "milioigarren"),  # norm 203
    (1000001, "milioi bat eta batgarren"),  # norm 203
    (2000000, "bi milioigarren"),
)

# Nouns are invariable after a numeral (bi euro); one unit puts "bat" after
# the noun (euro bat), any larger number precedes it (norm 203 §4). As
# elsewhere in num2words, an int amount is read as cents.
TEST_CASES_CURRENCY = (
    (0, "zero euro"),
    (1, "zero euro eta zentimo bat"),
    (100, "euro bat"),
    (200, "bi euro"),
    (2100, "hogeita bat euro"),
    (100000000, "milioi bat euro"),  # norm 203
    (101, "euro bat eta zentimo bat"),
    (1.01, "euro bat eta zentimo bat"),
    (3.25, "hiru euro eta hogeita bost zentimo"),  # norm 203
    (0.5, "zero euro eta berrogeita hamar zentimo"),
    (-500, "minus bost euro"),
)


class Num2WordsEUTest(TestCase):

    def test_number(self):
        for test in TEST_CASES_CARDINAL:
            self.assertEqual(num2words(test[0], lang='eu'), test[1])

    def test_number_options(self):
        for number, options, expected in TEST_CASES_CARDINAL_OPTIONS:
            self.assertEqual(num2words(number, lang='eu', **options),
                             expected)

    def test_ordinal(self):
        for test in TEST_CASES_ORDINAL:
            self.assertEqual(num2words(test[0], lang='eu', ordinal=True),
                             test[1])

    def test_ordinal_options(self):
        self.assertEqual(num2words(5, lang='eu', to='ordinal', bortz=True),
                         "borzgarren")  # norm 203
        self.assertEqual(num2words(15, lang='eu', to='ordinal', bortz=True),
                         "hamaborzgarren")  # norm 203
        self.assertEqual(
            num2words(60, lang='eu', to='ordinal', hiruretan_hogei=True),
            "hiruretan hogeigarren")

    def test_ordinal_num(self):
        self.assertEqual(num2words(1, lang='eu', to='ordinal_num'), "1.")
        self.assertEqual(num2words(21, lang='eu', to='ordinal_num'), "21.")

    def test_year(self):
        self.assertEqual(num2words(1984, lang='eu', to='year'),
                         "mila bederatziehun eta laurogeita lau")

    def test_currency(self):
        for test in TEST_CASES_CURRENCY:
            self.assertEqual(num2words(test[0], lang='eu', to='currency'),
                             test[1])

    def test_currency_terse_cents(self):
        self.assertEqual(
            num2words(3.25, lang='eu', to='currency', cents=False),
            "hiru euro eta 25 zentimo")

    def test_currency_unknown(self):
        with self.assertRaises(NotImplementedError):
            num2words(1, lang='eu', to='currency', currency='USD')

    def test_errors(self):
        with self.assertRaises(OverflowError):
            num2words(10 ** 24, lang='eu')
        with self.assertRaises(TypeError):
            num2words(-1, lang='eu', ordinal=True)
        with self.assertRaises(TypeError):
            num2words(1.5, lang='eu', ordinal=True)
        with self.assertRaises(TypeError):
            CONVERTER_CLASSES['eu'].to_cardinal('bost')

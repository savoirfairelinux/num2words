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

# Basque (euskara), registered as 'eu'. The module is named after the
# ISO 639-2 code because lang_EU.py already holds the shared base class for
# European languages.
#
# Forms follow Euskaltzaindia, the Royal Academy of the Basque Language:
# norm 7 "Zenbakien idazkeraz" (1994) and norm 203 "EBO (VI). Zenbakizko
# adierazpenak" (2025).
#
# - Vigesimal tens: hogei (20), berrogei (40), hirurogei (60), laurogei (80);
#   "-ta" joins the remainder 1-19: hogeita bat (21), laurogeita hemeretzi.
# - Hundreds take "eta" before the rest: ehun eta bat, berrehun eta hogeita
#   bost.
# - Between larger terms "eta" appears once, before the last term, unless
#   that term already carries its own: mila eta ehun, but mila ehun eta
#   zazpi; bi milioi eta zazpiehun mila.
# - Long scale: milioi (10^6), mila milioi (10^9), bilioi (10^12), trilioi
#   (10^18). A scale word counted once takes a following "bat": milioi bat.
# - Ordinals add "-garren" (bost loses its t: bosgarren); 1st is "lehen";
#   a trailing "milioi bat" becomes "milioigarren".
#
# The keyword arguments bortz, hamazortzi and hiruretan_hogei select the
# alternative forms both norms list in parentheses.

from __future__ import division, print_function, unicode_literals

from .base import Num2Word_Base
from .currency import parse_currency_parts

BELOW_TWENTY = ['', 'bat', 'bi', 'hiru', 'lau', 'bost', 'sei', 'zazpi',
                'zortzi', 'bederatzi', 'hamar', 'hamaika', 'hamabi',
                'hamahiru', 'hamalau', 'hamabost', 'hamasei', 'hamazazpi',
                'hemezortzi', 'hemeretzi']

# Multiples of twenty, indexed by n // 20
SCORES = ['', 'hogei', 'berrogei', 'hirurogei', 'laurogei']
SCORES_EASTERN = ['', 'hogei', 'berrogei', 'hiruretan hogei',
                  'lauretan hogei']

HUNDREDS = ['', 'ehun', 'berrehun', 'hirurehun', 'laurehun', 'bostehun',
            'seiehun', 'zazpiehun', 'zortziehun', 'bederatziehun']

# Long scale: each word is a million times the previous one
SCALES = ['milioi', 'bilioi', 'trilioi']

AND = 'eta'
ONE = 'bat'


class Num2Word_EUS(Num2Word_Base):
    CURRENCY_FORMS = {
        'EUR': (('euro', 'euro'), ('zentimo', 'zentimo')),
    }

    def setup(self):
        self.negword = "minus "
        self.pointword = "koma"
        self.MAXVAL = 10 ** (6 * (len(SCALES) + 1))

    def _variant(self, word, opts):
        if opts['bortz']:
            word = word.replace('bost', 'bortz')
        if opts['hamazortzi']:
            word = word.replace('hemezortzi', 'hamazortzi')
        return word

    def _below_hundred(self, n, opts):
        if n < 20:
            return self._variant(BELOW_TWENTY[n], opts)
        scores = SCORES_EASTERN if opts['hiruretan_hogei'] else SCORES
        score = scores[n // 20]
        if n % 20 == 0:
            return score
        return score + 'ta ' + self._variant(BELOW_TWENTY[n % 20], opts)

    def _segment(self, n, opts):
        parts = []
        if n >= 100:
            parts.append(self._variant(HUNDREDS[n // 100],
                                       dict(opts, hamazortzi=False)))
        if n % 100:
            parts.append(self._below_hundred(n % 100, opts))
        return (' %s ' % AND).join(parts)

    def _join_terms(self, terms):
        # A single "eta" before the last term, unless it carries its own
        if len(terms) == 1:
            return terms[0]
        last = terms[-1]
        separator = ' ' if (' %s ' % AND) in last else ' %s ' % AND
        return ' '.join(terms[:-1]) + separator + last

    def _below_million(self, n, opts):
        thousands, rest = divmod(n, 1000)
        terms = []
        if thousands == 1:
            terms.append('mila')
        elif thousands > 1:
            terms.append(self._segment(thousands, opts) + ' mila')
        if rest:
            terms.append(self._segment(rest, opts))
        return self._join_terms(terms)

    def _int_to_words(self, n, opts):
        if n == 0:
            return 'zero'
        groups = []
        while n:
            n, group = divmod(n, 10 ** 6)
            groups.append(group)
        terms = []
        for i in range(len(groups) - 1, 0, -1):
            if groups[i] == 1:
                terms.append(SCALES[i - 1] + ' ' + ONE)
            elif groups[i]:
                terms.append(self._below_million(groups[i], opts) +
                             ' ' + SCALES[i - 1])
        if groups[0]:
            terms.append(self._below_million(groups[0], opts))
        return self._join_terms(terms)

    def to_cardinal(self, value, bortz=False, hamazortzi=False,
                    hiruretan_hogei=False):
        opts = {'bortz': bortz, 'hamazortzi': hamazortzi,
                'hiruretan_hogei': hiruretan_hogei}
        try:
            assert int(value) == value
        except (ValueError, TypeError, AssertionError):
            return self._float_to_words(value, opts)

        out = ''
        if value < 0:
            value = abs(value)
            out = self.negword
        if value >= self.MAXVAL:
            raise OverflowError(self.errmsg_toobig % (value, self.MAXVAL))
        return out + self._int_to_words(int(value), opts)

    def _float_to_words(self, value, opts):
        # As in the base class: decimal digits read one by one
        try:
            float(value) == value
        except (ValueError, TypeError, AssertionError, AttributeError):
            raise TypeError(self.errmsg_nonnum % value)

        pre, post = self.float2tuple(float(value))
        post = str(post)
        post = '0' * (self.precision - len(post)) + post

        out = [self.to_cardinal(pre, **opts)]
        if value < 0 and pre == 0:
            out = [self.negword.strip()] + out
        out.append(self.pointword)
        for digit in post[:self.precision]:
            out.append(self.to_cardinal(int(digit), **opts))
        return ' '.join(out)

    def to_ordinal(self, value, bortz=False, hamazortzi=False,
                   hiruretan_hogei=False):
        self.verify_ordinal(value)
        if value == 1:
            return 'lehen'
        words = self.to_cardinal(value, bortz=bortz, hamazortzi=hamazortzi,
                                 hiruretan_hogei=hiruretan_hogei)
        # A scale word counted once drops its "bat": milioigarren
        for scale in SCALES:
            if words.endswith(scale + ' ' + ONE):
                words = words[:-len(' ' + ONE)]
                break
        # bost and bortz lose their final consonant: bosgarren, borzgarren
        if words.endswith('bost'):
            words = words[:-1]
        elif words.endswith('bortz'):
            words = words[:-2] + 'z'
        return words + 'garren'

    def to_ordinal_num(self, value):
        self.verify_ordinal(value)
        return '%s.' % value

    def to_currency(self, val, currency='EUR', cents=True,
                    separator=' eta', adjective=False):
        # Nouns are invariable after a numeral (bi euro); one unit puts
        # "bat" after the noun (euro bat), any larger number precedes it
        # (hogeita bat euro, milioi bat euro).
        left, right, is_negative = parse_currency_parts(val)
        try:
            cr1, cr2 = self.CURRENCY_FORMS[currency]
        except KeyError:
            raise NotImplementedError(
                'Currency code "%s" not implemented for "%s"' %
                (currency, self.__class__.__name__))

        def amount(count, noun, verbose=True):
            if not verbose:
                return '%02d %s' % (count, noun)
            if count == 1:
                return '%s %s' % (noun, ONE)
            return '%s %s' % (self.to_cardinal(count), noun)

        out = self.negword if is_negative else ''
        out += amount(left, cr1[0])

        has_decimal = isinstance(val, float) or str(val).find('.') != -1
        if has_decimal or right > 0:
            out += '%s %s' % (separator, amount(right, cr2[0], cents))
        return out

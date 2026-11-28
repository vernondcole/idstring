#!/usr/bin/env python3
"""
Test code for the IDstring package
"""
__author__ = 'vernon'

import sys, os
mommy = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(1, mommy)  # use the local copy, not some system version

import idstring
from idstring.idstring import IDstring, InvalidIdError
import unittest
import random
from contextlib import contextmanager

dummy_seed = None  # Glabal variable used for ephemeral seed storage

def assertion(seen, expected, seed=None):
    assert str(seen) == expected, 'Value is "%s". expected "%s"' % (seen, expected)
    if seed:
        assert dummy_seed == seed, 'seed returned was "%s" expected "%s"' % (seen, dummy_seed)


# the seedstore function will be called back with an IDstring object as its only argument
def dummy(idstr):  # nonfunctional seedstore function
    global dummy_seed
    d = idstr.get_seed()      # the seed we need to preserve
    dummy_seed = d      # just store it in a global variable for test purposes


class Test1(unittest.TestCase):
    def test1(self):
    #test building a factory
        fact = IDstring(seed='90a', host='1234', seedstore=dummy)
    #value comes back unchanged
        assertion(fact, '90A1234A', None)
    #try the next value
        x = fact + 1
        assertion(x, '90B12348', '90B')


class Test2(unittest.TestCase):
    def test2(self):
    #test the carry
        fact = IDstring(seed='000Y', host='ppp', seedstore=dummy)
        x = fact + 1
        assertion(x, '0010PPP9', '0010')
    def test2a(self):
        #test carry out of top digit
        fact = IDstring(seed='YYYY')
        x = fact + 1
        assertion(x, '10000X')


class Test3(unittest.TestCase):
    def test3(self):
        # test the checksum interface
        assert IDstring.sumcheck('TESTME2K'), 'valid checksum shown as invalid'
        try:
            assert IDstring('TESTME3K'), 'invalid checksum should not pass'
        except InvalidIdError:
            pass
        else:
            self.fail('Did not see OutOfRangeError')

    def test3b(self):
        assert not IDstring.sumcheck('TSETME2K'), 'invalid checksum should not pass'


class Test4(unittest.TestCase):
        # test the dirty word eliminator

    def test4(self):    #test that we skip bad words on the right
        f = IDstring(seed='dcasr')
        assertion(f, 'DCASRV')
        x = f + 1
        assertion(x, 'DCASTR')  #skips the bad word 'ass'

    def test4b(self):
        #test that we skip bad words on the left
        f = IDstring(seed='fucjyyy', seedstore=dummy)
        x = f + 1             #skip you, too, buddy
        assertion(x, 'FUCL000U', 'FUCL000')

    def test4c(self):   # test the case where a checksum causes a bad word
        f = IDstring(seed='000vfub', seedstore=dummy)
        x = f + 1             # '000VFUC' has a checksum of 'K'
        assertion(x, '000VFUDH', '000VFUD')

    def test4d(self):   # test the case where a host field causes a bad word
        f = IDstring(seed='0ct', host='nt', seedstore=dummy)
        x = f + 1             #
        assertion(x,'0CVNTG', '0CV')


class Test5(unittest.TestCase):
    # test the checksum algorithm as a whole
    def test5(self):
        alphabet = IDstring.ALPHABET
        def ranlets(size,allowed=alphabet):    # a function to generate a random string of our alphabet
            randomstring = ''.join([allowed[random.randint(0, len(allowed) - 1)] for x in range(size)])
            return randomstring

        # run the test using many different random strings
        for N in range(1000):
            jumble = IDstring(seed=ranlets(random.randint(2, 20)))  # make a random length random string
            for i,should_be in enumerate(jumble):                   # for each character in that string
                others = list(alphabet)                             # replace it with every other possible character
                others.remove(should_be)
                for c in others:   #try every possible other value for this character
                    mumble = ''.join([jumble[:i], c, jumble[i+1:]])
                    assert not IDstring.sumcheck(mumble), 'IDstring "%s" should fail checksum'
            # now test digit flips
            # -- swap a character with its next door neighbor
            # (this is the most common transcription error when humans are involved)
            # Note: this algorithm will not detect flips of the first and last characters of its alphabet
            #   (called a 0-9 flip when only decimal digits are used)
            #
            for i in range(len(jumble)-1):
                j = i+1     # skip test of letters are the same -- or if letters are first and last
                if jumble[i] != jumble[j] and {jumble[i],jumble[j]} != {alphabet[0],alphabet[-1]}:
                    s = list(jumble)
                    s[j], s[i] = s[i], s[j]        # swap two characters
                    mumble = ''.join(s)
                    assert not IDstring.sumcheck(mumble), 'checksum error in "%s" when changed to "%s"'%(jumble,mumble)


class Test6(unittest.TestCase):
# test weird extra functions
    def test6(self):
        # seed in binary is deprecated
        self.assertRaises(idstring.InvalidIdError, IDstring, [], **{'seed': 0})

        f = IDstring(seed='0')
        assertion(f, '00')
        x = f + 1
        assertion(x, u'1X')
        x = f + 1   # !! do not use this terrible side effect !!!
        self.assertNotEqual(x, '2V')

        x += 1
        assertion(x, '2V')
        self.assertRaises(ValueError, int, *[x], **{})  # deprecated function int(IDstring)


    @contextmanager
    def weird_alphabet(self, weird):
        keep = IDstring.ALPHABET
        IDstring.ALPHABET = weird
        try:
            yield None
        finally:
            IDstring.ALPHABET = keep

    def test6b(self):
        # change the class alphabet to hexadecimal
        with self.weird_alphabet('0123456789ABCDEF'):
            # put a checksum on a hexadecimal number
            f = IDstring(seed='7FFF')
            assertion(f, '7FFFC')


class Test7(unittest.TestCase):
    #  Testing hash
    def test7a(self):
    #test building a factory with a variant hash
        fact = IDstring(None, '90a', '1234', dummy, hash='0')
    #value comes back unchanged
        assertion(fact, '90A1234Y', None)
        IDstring.sumcheck(fact, hash='0')
    #try the next value
        x = fact + 1
        assertion(x, '90B1234X', '90B')

    def test7b(self):
    #test the carry
        fact = IDstring(None, '000Y', 'ppp', dummy, '0')
        x = fact + 1
        assertion(x, '0010PPP2', '0010')

    def test7c(self):
        # test the checksum interface
        assert IDstring.sumcheck('TESTME29', hash='0'), 'valid checksum shown as invalid'
        try:
            assert IDstring('TESTME39', hash='0'), 'invalid checksum should not pass'
        except InvalidIdError:
            pass
        else:
            self.fail('Did not see OutOfRangeError')

    def test7d(self):
        assert not IDstring.sumcheck('TESTME29'), 'invalid checksum should not pass (default hash)'

    def test7e(self):
        assert not IDstring.sumcheck('TESTME29', hash='XX'), 'invalid checksum should not pass (different hash)'


class Test8(unittest.TestCase):
    #  Testing with no checksum (hash=None)
    def test8a(self):
    #test building a factory with a null hash
        fact = IDstring(None, '5GA', '1234', dummy, None)
    #value comes back unchanged
        assertion(fact, '5GA1234', None)
        IDstring.sumcheck(fact, hash=None)
    #try the next value
        x = fact + 1
        assertion(x, '5GB1234', '5GB')

    def test8b(self):
        x = IDstring('ADD', seedstore=dummy, hash=None, alphabet='abcd', case_shift=str.lower)
        x += 1
        assertion(x, 'baa', 'baa')

        x = IDstring(seed='DDDD', seedstore=dummy, hash=None, alphabet='ABCD')
        x += 1
        assertion(x, 'AAAAA')

        self.assertFalse(IDstring.sumcheck('ABAD1', hash=None, alphabet='ABCD'))

class Test9(unittest.TestCase):
    # testing that case_shift=None will not shift case
    def test9(self):
        x = IDstring(seed='AbC', seedstore=dummy, hash=None, alphabet='ABCabc', case_shift=None)
        assertion(x, 'AbC')
        x += 1
        assertion(x, 'Aba')


class Test10(unittest.TestCase):
    # Test the dirty word filter in more depth
    @contextmanager
    def weird_words(self, weird):
        keep = IDstring.DIRTY_WORDS
        IDstring.DIRTY_WORDS = weird
        try:
            yield None
        finally:
            IDstring.DIRTY_WORDS = keep

    def test10(self):
        # try changing the dirty word list
        more_words = idstring.DEFAULT_DIRTY_WORDS + idstring.DIRTY_I_WORDS
        with self.weird_words(more_words):
            f = IDstring(seed='tBtist', alphabet='aBcit', case_shift=None, hash=None)  # a short mixed case alphabet
            f += 1  # carry should spell a three letter objectionabe word
            assertion(f, 'tBtiaa')  # The second "t" should be incremented to "a"


    def test11(self):
        # test carry out of range with alternate alphabet
        f = IDstring(seed='zzz', alphabet='abcz', case_shift=None)
        f += 1
        assertion(f, 'aaaaa')


class Test12(unittest.TestCase):
    # regression tests for version 2.1.5 fixes

    def test12a_value(self):
        # the .value property returns the string value
        f = IDstring(seed='90A', host='1234')
        self.assertEqual(f.value, '90A1234A')
        self.assertIs(type(f.value), str)

    def test12b_clone_inherits_host(self):
        # cloning an IDstring which has a host should not require repeating the host
        f = IDstring(seed='90A', host='1234')
        g = IDstring(f)
        assertion(g, '90A1234A')
        self.assertEqual(g.host, '1234')
        self.assertEqual(g.get_seed(), '90A')
        assertion(g + 1, '90B12348')
        # supplying the same host is still fine
        assertion(IDstring(f, host='1234'), '90A1234A')

    def test12c_clone_wrong_host(self):
        f = IDstring(seed='90A', host='1234')
        with self.assertRaises(InvalidIdError) as cm:
            IDstring(f, host='5678')
        self.assertIn('90A1234A', str(cm.exception))  # message names the id (not "None")

    def test12d_instance_sumcheck(self):
        # sumcheck() called on an instance checks that instance, using its own settings
        self.assertTrue(IDstring(seed='90A', host='1234').sumcheck())
        self.assertTrue(IDstring(seed='90A', host='1234', hash='0').sumcheck())
        self.assertTrue(IDstring(seed='abc', alphabet='abcd', case_shift=str.lower).sumcheck())
        self.assertTrue(IDstring(seed='5GA', hash=None).sumcheck())
        # an explicitly supplied argument still overrides the instance's setting
        self.assertFalse(IDstring(seed='90A', hash='0').sumcheck(hash='XX'))
        # an instance can still be used to check some other string
        self.assertTrue(IDstring(seed='90A').sumcheck('TESTME2K'))
        # calling on the class without a string is an error
        self.assertRaises(TypeError, IDstring.sumcheck)

    def test12e_context_not_shared(self):
        # each new factory gets its own context dictionary
        a = IDstring(seed='AAA')
        b = IDstring(seed='BBB')
        a.context['x'] = 1
        self.assertEqual(b.context, {})
        # but the context follows a factory as it is incremented
        a2 = a + 1
        self.assertIs(a2.context, a.context)
        # and a supplied context is used as given
        mine = {'conn': None}
        self.assertIs(IDstring(seed='CCC', context=mine).context, mine)

    def test12f_bad_seed_type(self):
        with self.assertRaises(InvalidIdError) as cm:
            IDstring(seed=123)
        self.assertIn('Invalid seed', str(cm.exception))


class Test13(unittest.TestCase):
    # the 64 character BASE64_ALPHABET (version 2.2.0)
    B64 = idstring.BASE64_ALPHABET

    def test13a_alphabet(self):
        self.assertEqual(len(self.B64), 64)
        self.assertEqual(len(set(self.B64)), 64)  # no duplicates
        self.assertIs(idstring.BASE64_ALPHABET, idstring.idstring.BASE64_ALPHABET)  # exported by the package
        # every character must be in the GSM 03.38 basic character set (no escape sequences) for SMS
        gsm_basic = ('@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ\x1bÆæßÉ !"#¤%&\'()*+,-./0123456789:;<=>?'
                     '¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà')
        self.assertEqual(len(gsm_basic), 128)
        for c in self.B64:
            self.assertIn(c, gsm_basic)

    def test13b_increment_keeps_case(self):
        f = IDstring(seed='0aZ', alphabet=self.B64, case_shift=None, hash=None)
        assertion(f, '0aZ')
        assertion(f + 1, '0aa')  # 'Z' is followed by 'a'
        assertion(IDstring(seed='0z', alphabet=self.B64, case_shift=None, hash=None) + 1, '0-')
        assertion(IDstring(seed='0-', alphabet=self.B64, case_shift=None, hash=None) + 1, '0_')

    def test13c_carry(self):
        f = IDstring(seed='0_', alphabet=self.B64, case_shift=None, hash=None)
        assertion(f + 1, '10')  # '_' is the last character, so it carries
        f = IDstring(seed='__', alphabet=self.B64, case_shift=None, hash=None)
        assertion(f + 1, '100')  # carry out of the top digit adds a '1', as with the default alphabet

    def test13d_checksum(self):
        f = IDstring(seed='Ab9-x', host='Zz', alphabet=self.B64, case_shift=None)
        self.assertTrue(f.sumcheck())
        self.assertEqual(f.get_seed(), 'Ab9-x')
        g = f + 1
        assertion(g, IDstring.checksum('Ab9-yZz', alphabet=self.B64))
        self.assertTrue(g.sumcheck())
        # the round trip through a plain string works
        self.assertEqual(IDstring(str(g), host='Zz', alphabet=self.B64, case_shift=None), g)
        # a case change is a different character, so it must fail the checksum
        self.assertFalse(IDstring.sumcheck(str(f).swapcase(), alphabet=self.B64, case_shift=None))

    def test13e_checksum_detects_errors(self):
        # every single-character substitution, and every swap of unlike neighbours, must be detected
        # (except swapping the first and last characters of the alphabet, as with any Luhn mod N)
        for seed in ['0aZ-_', 'Hello_World', 'z9-Q0']:
            good = str(IDstring(seed=seed, alphabet=self.B64, case_shift=None))
            for i, should_be in enumerate(good):
                for c in self.B64:
                    if c != should_be:
                        bad = good[:i] + c + good[i+1:]
                        self.assertFalse(IDstring.sumcheck(bad, alphabet=self.B64, case_shift=None), bad)
            for i in range(len(good) - 1):
                a, b = good[i], good[i+1]
                if a != b and {a, b} != {self.B64[0], self.B64[-1]}:
                    bad = good[:i] + b + a + good[i+2:]
                    self.assertFalse(IDstring.sumcheck(bad, alphabet=self.B64, case_shift=None), bad)

    def test13f_dirty_words_any_case(self):
        # the dirty word filter is case independent, so mixed-case words are skipped too
        for seed, expected in [('0dCasr', '0dCast'),   # '0dCass' is skipped
                               ('0bAsr', '0bAst'),     # '0bAss' is skipped
                               ('0FuCj', '0FuCl')]:    # '0FuCk' is skipped
            f = IDstring(seed=seed, alphabet=self.B64, case_shift=None, hash=None)
            x = f + 1
            assertion(x, expected)
            for bad_word in IDstring.DIRTY_WORDS:
                self.assertNotIn(bad_word, str(x).upper())


class Test14(unittest.TestCase):
    # regression tests for bugs found while adding BASE64_ALPHABET (version 2.2.0)

    def test14a_dirty_word_at_end_without_checksum(self):
        # with hash=None, a bad word at the very end of the id used to raise IndexError
        x = IDstring(seed='0ASR', hash=None) + 1  # next would be '0ASS'
        assertion(x, '0AST')

    def test14b_dirty_word_in_middle_without_checksum(self):
        # with hash=None, the filter used to change the wrong character and drop the last one
        x = IDstring(seed='ASRY', hash=None) + 1  # next would be 'ASS0'
        assertion(x, 'AST0')

    def test14c_dirty_word_with_host_without_checksum(self):
        x = IDstring(seed='0ASR', host='12', hash=None) + 1  # next would be '0ASS12'
        assertion(x, '0AST12')
        self.assertEqual(x.get_seed(), '0AST')

    def test14d_class_sumcheck_case_shift_none(self):
        # case_shift=None means "do not shift case", the same as when creating an IDstring
        self.assertFalse(IDstring.sumcheck('ab', hash=None, alphabet='AB', case_shift=None))
        self.assertTrue(IDstring.sumcheck('AB', hash=None, alphabet='AB', case_shift=None))
        # leaving case_shift out still uses the default (upper case)
        self.assertTrue(IDstring.sumcheck('ab', hash=None, alphabet='AB'))
        self.assertTrue(IDstring.sumcheck('testme2k'))


if __name__ == "__main__":
    unittest.main()

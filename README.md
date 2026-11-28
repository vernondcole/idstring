idstring
========

Python module to create alpha-numeric serial number strings with a check digit, with smart incrementing.

an IDstring is a string-like object which can be incremented, to produce
a series of serial-number-like strings, consisting of Arabic digits and upper case letters,
skipping those which can be easily misinterpreted ("oh", "I", "Q", and Zed) and which has
(by defaut) an optional Luhn-N check digit, capable of detecting any single-letter error and most other errors.

Programmers may define alternate alphabets, alternate lists of "dirty" words (which are skipped),
a fixed subfield for generating serial number from multiple sources, and a hash code to create unique check
digits algorithms for multiple projects. Passing a hash code of None will surpress check digit operation.

For more explanation, please refer to [the wiki on github](https://github.com/vernondcole/idstring/wiki)

class IDstring generates (and checks) alphanumeric serial number strings with a checksum

### changes:

* 2018 Update: Still works fine in Python 3.6. No issues have been filed, no bugs reported.
 
* 2022 Update: works with Python 3.10. Python 2.7 dropped. Version 2.0.1

* Version 2.0: 
* Added ability to pass hash=None to turn off checksums.
* Support for lower-case letters in alphabets.
* Assigning alternate alphabets (etc.) during instance creation.
* Choice of automatic case shift upper, lower, or None. 
* Some small breaking changes. Especially . . .
* The use of IdString(seed='sss') syntax is required in usual cases when manually creating a new instance.
* The wonky 5-bit binary conversion functions, which only worked with the default alphabet, have been removed.
* Version 2.1:
* adds a .context dictionary to the IDstring object which a seedstore method can use to store its operating context.
* Version 2.1.5:
* Requires Python 3.11 or newer. (Users of older Pythons will continue to get version 2.1.4.)
* Bug fixes: the .value property now returns the string; IDstring(existing_id) copies the host of an id which has one;
  my_id.sumcheck() checks the instance using its own hash, alphabet and case_shift;
  each new IDstring factory gets its own .context dictionary (they had been sharing one).
* Tests now run automatically on GitHub Actions for every pull request.
* Version 2.2.0:
* New constant `idstring.BASE64_ALPHABET`: 64 case-sensitive characters (0-9, A-Z, a-z, "-" and "_"),
  all from the GSM 03.38 SMS basic character set, so IDs can be sent by SMS text and used in URLs without escaping.
  Each character carries 6 bits instead of 5. Use it with `case_shift=None`, for example:
  `IDstring(seed='0aZ', alphabet=idstring.BASE64_ALPHABET, case_shift=None)`.
  It includes look-alike characters (0/O, 1/l/I), so it is best for machine-read IDs.
* Bug fix: with checksums turned off (hash=None), the dirty word filter could crash or drop a character.
* Bug fix: `IDstring.sumcheck(s, case_shift=None)` now means "do not shift case" (it used to upper-case),
  the same meaning as when creating an IDstring.

### operation:
IDstring extends the built-in str class, using an __ADD__ method which accepts the integer ONE.
Adding 1 to an instance of the class will generate a new instance with an incremented value (and a new checksum).

So, in short, you can generate serial numbers like this:

    serial = idstring.IDstring(seed='1Y3R9C')
    while serial.startswith('1'):  # notice that it is like a string, so .startswith works.
        serial += 1  # Increments the string & generates a new checksum.
        print(serial)

Starting from "1Y3R9CB" (the seed plus its check digit), the loop runs 925,387 times, ending with:
```
1YYYYVA
1YYYYW8
1YYYYX6
1YYYYY4
200000X
```
Incrementation flows smoothly through the alphabet -- "9" increments to "A". Incrementing "Y" gives "0" and 
causes a carry to increment the next digit. If you run out of digits, a "1" is prepended to the string.
(By default. Alternate alphabets increment in their implied order. 
The actual code for a new leading digit is: "carry_digit = '1' if self.alphabet[0] == '0' else self.alphabet[0]")

The "Luhn mod N" algorithm is used (unless disabled) to add another digit (from the same alphabet) as a check digit.

The routine will automatically skip over patterns which contain substrings matching a list of "Dirty Words."
Without that filter, the above example would have produced 925,396 results; the filter skipped 9 objectionable values.

You can override the supplied alphabet and objectionable word lists. Alternate alphabets overflow correctly.

You may supply an optional call-back function to assist in maintaining the persistence of the serial number
sequence of multiple program runs.

The Luhn-N check digit will detect any single character substitution, any inversion of adjacent characters
(except the first and last character in the alphabet: i.e. 0<->Y for the supplied default) and most other errors.

The default alphabet consists of [0-9] and [A-Y] dropping "I", "O", and "Q".

Provision is made for a fixed subfield (of user defined length) between the check digit and the incrementing
field, so that multiple sites can produce non-overlapping series of numbers.  This subfield and the check digit
are included in the "dirty word" checking.

### still don't understand?
Read the source, Luke. 
https://pypi.org/project/idstring/#files

Read (and then test run) the program sample_seedstore.py to see how it works.

Run "python sample_seedstore.py" from multiple terminals to observe how it uses
a one-row SQL database to maintain the seed value and gives unique values.

### installation:
Installation uses the usual Python methods:

    pip install idstring

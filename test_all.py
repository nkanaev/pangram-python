from pangram_naive import number_profiles, initial_text_constants


def test_number_profiles():
    profiles = number_profiles()
    #                           e  f  g  h  i  l  n  o  r  s  t  u  v  w  x  y
    assert profiles[1].arr == [1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]  #  one (no plural)
    assert profiles[2].arr == [0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0]  #  two
    assert profiles[3].arr == [2, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0]  #  three
    assert profiles[15].arr == [2, 2, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0]  #  fifteen
    assert profiles[23].arr == [3, 0, 0, 1, 0, 0, 1, 0, 1, 1, 3, 0, 0, 1, 0, 1]  #  twenty-three


def test_initial_constants():
    profiles = number_profiles()
    constants = initial_text_constants("This pangram contains and", profiles)
    #                    a  b  c  d  e  f  g  h  i  j  k  l  m  n   o   p  q  r  s  t  u  v  w  x  y  z
    assert constants == [5, 1, 2, 2, 7, 2, 2, 2, 4, 1, 1, 1, 2, 10, 11, 2, 1, 2, 8, 7, 1, 2, 5, 1, 1, 1]

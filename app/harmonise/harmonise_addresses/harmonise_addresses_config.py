# Codes of the 2011 census fields used by the twin.
# nj17_eq_1 was checked against the districts: it
# is high in Mladost and close to zero in Pancharevo.
RESIDENTS_FIELD = "nbroi_lica"
DWELLINGS_FIELD = "nn_jilisht"
HEATED_DWELLINGS_FIELD = "nj17_eq_1"
BUILT_YEAR_FIELD = "nbuildingy"

# Building years outside this range are
# placeholders of the census, not real years.
MIN_BUILT_YEAR = 1800
MAX_BUILT_YEAR = 2011

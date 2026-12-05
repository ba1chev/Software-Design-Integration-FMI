# Index of the Wayback Machine captures of a URL.
# Scheme and www. are normalised by the index, so
# one query covers all variants of the page.
CDX_URL = "https://web.archive.org/cdx/search/cdx"

# Raw capture as it was served, without the
# Wayback toolbar ("id_" after the timestamp).
CAPTURE_URL = "https://web.archive.org/web/{timestamp}id_/{url}"

# Timestamp format of the index, in UTC.
TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"

# Seconds between two captures, to stay polite
# to a free public service.
DELAY_SECONDS = 1.5

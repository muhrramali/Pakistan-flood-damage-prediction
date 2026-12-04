# Data audit

The district CSV contains 30 distinct district–event keys across 21 province–district pairs. Event counts are 8, 4, 11 and 7 for 2010, 2011, 2022 and 2025. Fifteen districts appear once, three appear twice and three appear three times. The sample is sparse and contains selected affected districts. Unlisted districts have unknown outcomes.

Houses damaged ranges from 779 to 120,000, houses destroyed from 481 to 120,000, and fatalities from 12 to 210. These columns contain counts and no zeros. The fitted outcomes are houses damaged and fatalities, analyzed separately with log1p. The distinction between damaged and destroyed categories in individual source reports requires verification.

The national CSV has 16 annual rows for 2010–2025. The province CSV has 15 rows across four years. The timeline has five events, including 2012, which has no district observations. All four CSVs have no blank cells or exact duplicate rows. This does not rule out numeric sentinels or secondary estimates.

District and province records contain broad source labels. The repository contains neither source tables nor row-level page citations. The 2022 PDNA establishes national context but does not verify the compiled district records. Check source pages, reporting cutoffs, category definitions and district boundaries before interpreting counts as comparable measurements. Check province alias consistency before joining files. No geographic boundary dataset was found. National features repeat within events and are not independent district measurements.

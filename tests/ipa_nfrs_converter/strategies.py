from hypothesis import strategies as st

from ipa_nfrs_converter.domain.models import LargeCategory, MediumCategory, Requirement, SmallCategory

# 1. Requirement strategy
requirement_strategy = st.builds(
    Requirement,
    id=st.text(min_size=1),
    requirement=st.text(),
    is_duplicate=st.booleans(),
    is_important=st.booleans(),
    levels=st.dictionaries(st.text(), st.text()),
    ops_cost_impact=st.one_of(st.none(), st.text()),
    notes=st.one_of(st.none(), st.text()),
)

# 2. SmallCategory strategy
small_category_strategy = st.builds(
    SmallCategory,
    name=st.text(),
    description=st.text(),
    requirements=st.lists(requirement_strategy, max_size=10),
)

# 3. MediumCategory strategy
medium_category_strategy = st.builds(
    MediumCategory,
    name=st.text(),
    small_categories=st.lists(small_category_strategy, max_size=5),
)

# 4. LargeCategory strategy
large_category_strategy = st.builds(
    LargeCategory,
    name=st.text(),
    medium_categories=st.lists(medium_category_strategy, max_size=3),
)

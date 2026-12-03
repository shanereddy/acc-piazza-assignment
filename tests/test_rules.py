import pytest
from datetime import datetime, timezone, timedelta
from rules import is_post_live, user_is_author, user_wants_different_reaction

now = datetime.now(timezone.utc).replace(tzinfo=None)

# is_post_live
@pytest.mark.parametrize("now, expires_at, result", [
  (now, now + timedelta(seconds=1), True),
  (now + timedelta(seconds=1), now, False),
  (now, now, False),
])
def test_is_post_active_boundaries(now, expires_at, result):
  assert is_post_live(now, expires_at) == result  

# user_is_author
@pytest.mark.parametrize("author_id, user_id, result", [
  (1, 3, False),
  (1, 1, True)
])
def test_user_is_author_boundaries(author_id, user_id, result):
  assert user_is_author(author_id, user_id) == result

# user_wants_different_reaction
@pytest.mark.parametrize("existing_reaction, new_reaction, result", [
  ("like", "like", False),
  ("like", "dislike", True)
])
def test_user_wants_different_reaction_boundaries(existing_reaction, new_reaction, result):
  assert user_wants_different_reaction(existing_reaction, new_reaction) == result
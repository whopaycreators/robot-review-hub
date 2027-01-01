# Robot Review Hub: how to add stories

Public repository. Never write the owner's name, email, address, or the names of any of his other businesses in any file or commit. One exception, by the owner's decision on 2026-12-31: the NEEDRIX links in the footer, on the About and Privacy pages, and in the newsletter and report band above the footer stay. Do not add NEEDRIX to stories.
Commit as: `git -c user.name="Robot Review Hub" -c user.email="robotreviewhub@users.noreply.github.com" commit`.

1. Add `content/news/<slug>.md`, copying the header layout of an existing story. `date` is when the news happened, `added` is today.
2. Every story needs at least one https source that you opened and read. No facts, numbers, or quotes that are not in the source. Label company claims. Say what is unknown. Skip a story if it cannot be checked.
3. Write in your own words, in plain English a non-expert can follow. 120 to 300 words. Never copy sentences from a source. Neutral tone.
4. Never claim we tested a product.
5. Do not repeat a story already in `content/news`.
6. When news changes a robot profile, guide, or price, update that page and set `updated: YYYY-MM-DD` in its header.
7. `lead: yes` puts a story at the top of the home page. Remove it from the old one.
8. Run `python3 build.py` (needs `pip install markdown`). It stops on broken links or missing sources. Commit `content/` and `docs/` together and push to `main`. The site updates in a few minutes.
9. Optional picture: put a 1600x900 JPG in `static/img/` and add `image`, `image_alt` and `image_by` to the story header. Label anything that is not a real photo as an illustration. It also becomes the share preview.

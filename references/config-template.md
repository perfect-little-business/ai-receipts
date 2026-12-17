# AI Receipts settings

name:
business_one_liner:
timezone:            # e.g. America/New_York
week_start: monday   # monday or sunday
output_dir:          # where each week's folder goes, e.g. ~/Documents/ai-receipts

voice_samples:       # files or pasted posts the draft should sound like
hook_list:           # optional file of opening lines to start from

own_products_named: true   # may the post name your own products? clients are always anonymous
never_name:          # extra names that must never appear, even disguised

offers:              # optional, one per post, rotating
  # - name:
  #   one_line:
  #   price_in_posts: false

extra_sources:       # agent logs or notes folders to read for the week (dated files)
codex: false
exclude_folders: []  # folder fragments whose sessions should not count
extra_repos: []      # repos to count commits in even if no session ran there

card_theme: private/theme.json   # optional
card_credit: AI Receipts by Perfect Little Business   # shown small on the card; change or remove it
series:              # e.g. "2027", with its week 1 start date

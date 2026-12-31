# snehabiradar.in

A plain website made from text files. You change the text, and `sync.py` builds the pages.

## Change something

| To change | Edit |
| --- | --- |
| Name, introduction, contact details and education | `content/profile.txt` |
| Work, grouped by type | `content/work.txt` |
| Jobs | `content/experience.txt` |
| Company logos | the `logos` folder, then the `logo` line for that job |
| Skills | `content/skills.txt` |
| Events | `events/events.txt` (photos go in `events/photos`) |
| Font | the `--font` line at the top of `styles.css` |
| Events shown on Home | `work: 1` to `6` and `news: 1` to `3` in `events/events.txt` |
| Feedback in Highlights | `content/highlights.txt` |
| Questions and answers | `content/faq.txt` |
| Services on Home, with their photos | `content/services.txt` |
| Main photo | `content/sneha.webp` (plain white background) |
| Colour | `--accent`, `--text` and `--accent-soft` at the top of `styles.css` |

On github.com, open the file, click the pencil, make the change and click **Commit changes**. The site rebuilds itself in a minute or two.

On your computer, run `python3 sync.py`, then open `index.html` to check the result.

Don't edit the `index.html` files. They are replaced on every build.

## Put it online

1. Create a public repository on GitHub and add everything in this folder, including the hidden `.github` folder.
2. In **Settings > Pages**, set **Source** to **GitHub Actions**.
3. In the same place, set **Custom domain** to `snehabiradar.in`.
4. Where you bought the domain, add these DNS records. Remove any other A record on `@`, but leave MX and TXT records alone.

| Type | Host | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | `your-github-username.github.io` |

5. When GitHub has checked the domain, tick **Enforce HTTPS**.

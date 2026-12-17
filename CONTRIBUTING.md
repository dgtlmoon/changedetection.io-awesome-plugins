# Adding a plugin to the list

1. Fork this repository.
2. Add your plugin at the end of `plugins.yml`.
3. Add its pictures to `screenshots/`.
4. Open a pull request.

That is all there is to edit. The README, `thumbnails/`, `pictures/` and `plugins.json` are built from
`plugins.yml` when the pull request is merged, and
[changedetection.io/plugins](https://changedetection.io/plugins) follows within a day: the plugin is
added to the list there and gets a page of its own at `changedetection.io/plugins/<id>`.

## The entry

    - id: osint
      name: OSINT Reconnaissance
      description: Monitor a domain or an IP address instead of a web page.
      author: Leigh Morresi and the changedetection.io contributors
      repo: https://github.com/dgtlmoon/changedetection.io-osint-processor
      pypi: changedetection.io-osint-processor
      license: AGPL-3.0
      type: processor
      min_version: 0.53.1
      features:
        - DNS records (A, AAAA, MX, NS, TXT, SOA, CAA) and DNSSEC validation
        - WHOIS registration, nameservers and the expiry date of the domain
      screenshots:
        - A change to the DNS records of a domain, as changedetection.io shows it
        - The OSINT settings of a monitor

| Key | What it is |
|---|---|
| `id` | A short name for the plugin, the end of the address of its page. 2 to 40 of `a-z`, `0-9` and `-`. |
| `name` | Its name, 40 characters at most. |
| `description` | One or two sentences on what it does, 200 characters at most. |
| `author` | Who made it, 80 characters at most. |
| `repo` | Its repository, on github.com, gitlab.com or codeberg.org. It has to be public. |
| `pypi` | The name of its package on pypi.org. |
| `license` | The licence of the plugin, as an SPDX name (`Apache-2.0`, `MIT`, `AGPL-3.0`, ...). |
| `type` | What it adds: `processor` (a new kind of monitor), `fetcher` (another way to fetch a page), `conditions`, `interface` (pages, settings, sidebar items) or `other`. |
| `min_version` | Optional. The oldest changedetection.io it works with, such as `0.71.2`. |
| `features` | Optional. What it does as a list, 12 lines at most, 90 characters each. Shown on the plugin's page. |
| `screenshots` | 1 to 6 lines. Each says what one picture shows, 120 characters at most. It is the caption, the alternative text and the file name of the picture on the website, so use the words somebody would search for, and say what the reader gets from it, not what is drawn. |
| `self_hosted_only` | Not for a pull request: set by the maintainers on a plugin that the hosted changedetection.io service does not offer. |
| `saas_included` | Not for a pull request: set by the maintainers on a plugin that comes with the paid hosted changedetection.io service. |

The version of the plugin is not in the entry: it is read from pypi.org every day, a new release shows
in the list without a pull request.

The text is shown as it is written: no markdown, no HTML, and none of `< > | [ ] \` or a backtick.

The longer text on a plugin's page at changedetection.io is written by the maintainers of the site. If
you have more to say about yours than fits here, say so in the pull request.

## The pictures

- One PNG for each line of `screenshots`: `screenshots/<id>.png` for the first line, `screenshots/<id>-2.png`
  for the second, then `-3` up to `-6`.
- Each 700 pixels wide or more and under 1.5 MB. 2000 pixels or more is sharp on every screen.
- The app itself, without a window or a background drawn around it: the website puts a window around each picture.
- The first one is the picture in the list, shown whole at any shape up to 16:10. A taller one loses its
  bottom there (on the plugin's own page it is shown whole).
- No addresses, names or anything else of yours that should not be public.

## What is checked

A pull request is checked by `scripts/build.py --check --online`: the keys above, the pictures, and that
the repository and the package exist. The package is then installed into the newest changedetection.io
image, which has to start with it and load it. Run the first part yourself with:

    pip install pyyaml pillow
    python scripts/build.py --check

After that it is read by a person. What is looked at:

- It does what it says, and nothing else. No requests to anywhere its description does not explain, nothing
  read or written outside the datastore of changedetection.io.
- Installing it leaves the packages of changedetection.io as they were: no requirement that downgrades one
  of them.
- Its licence allows it to be used, and so do the licences of what it depends on.

A plugin that stops working with the newest changedetection.io is taken off the list until it is fixed.

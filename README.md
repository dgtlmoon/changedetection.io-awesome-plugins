# Awesome plugins for changedetection.io

Did you know [changedetection.io](https://changedetection.io) can monitor more than web pages? A plugin
teaches it something new: another thing to watch for changes, another way to fetch a page, more
conditions, more pages in its interface. These are made by the people who use it.

Each plugin has its own page at [changedetection.io/plugins](https://changedetection.io/plugins), with
more about what it does.

Looking for another look instead? Those are
[skins](https://github.com/dgtlmoon/changedetection.io-awesome-skin-themes).

## The plugins

<!-- plugins:start -->
| | |
|---|---|
| <a href="https://changedetection.io/plugins/osint"><img src="thumbnails/osint.png" width="320" alt="OSINT Reconnaissance"></a> | **[OSINT Reconnaissance](https://changedetection.io/plugins/osint)**<br><br>Monitor a domain or an IP address instead of a web page. DNS, WHOIS, TLS certificates, open ports, BGP and email security in one text report, with an alert when any of it changes.<br><br>Processor · changedetection.io 0.53.1 or newer · AGPL-3.0 · self-hosted only<br><br>`pip install changedetection.io-osint-processor`<br><br>[About it](https://changedetection.io/plugins/osint) · [Source code](https://github.com/dgtlmoon/changedetection.io-osint-processor) |
| <a href="https://changedetection.io/plugins/sitemap-robots-monitor"><img src="thumbnails/sitemap-robots-monitor.png" width="320" alt="Sitemap & robots.txt Monitor"></a> | **[Sitemap & robots.txt Monitor](https://changedetection.io/plugins/sitemap-robots-monitor)**<br><br>Watch the sitemap and robots.txt of any website. Tells you in plain words which pages are new, removed or moved, what is wrong, and which search engines and AI crawlers are blocked.<br><br>Processor · changedetection.io 0.71.4 or newer · Apache-2.0 · **included in the [hosted service](https://changedetection.io)**<br><br>`pip install changedetection.io-sitemap-robots-monitor`<br><br>[About it](https://changedetection.io/plugins/sitemap-robots-monitor) · [Source code](https://github.com/dgtlmoon/changedetection.io-sitemap-robots-monitor) |
| <a href="https://changedetection.io/plugins/firecrawl"><img src="thumbnails/firecrawl.png" width="320" alt="Firecrawl Fetcher"></a> | **[Firecrawl Fetcher](https://changedetection.io/plugins/firecrawl)**<br><br>For tough to fetch web-pages, such as the ones that answer 403 Access denied. Gets the page through Firecrawl, with screenshots, the Visual Selector and prices for restock monitors.<br><br>Fetcher · changedetection.io 0.71.4 or newer · Apache-2.0 · **included in the [hosted service](https://changedetection.io)**<br><br>`pip install changedetection.io-firecrawl-fetcher`<br><br>[About it](https://changedetection.io/plugins/firecrawl) · [Source code](https://github.com/dgtlmoon/changedetection.io-firecrawl-fetcher) |
<!-- plugins:end -->

## Using one

A plugin is a Python package, installed into the environment that runs changedetection.io:

    pip install changedetection.io-osint-processor

or with Docker, where the image installs it at startup:

    environment:
      - EXTRA_PACKAGES=changedetection.io-osint-processor

Restart changedetection.io and the plugin is there. Where it shows up depends on what it adds: a
processor is picked when a monitor is added or edited, a fetcher under "Fetch method", and so on. The
page of each plugin says.

A plugin marked **self-hosted only** is for an installation of your own. It is not part of
changedetection.io itself and not offered on the hosted service.

A plugin marked **included in the hosted service** comes with a paid subscription at
[changedetection.io](https://changedetection.io), there is nothing to install.

## Before you install one

A plugin is code, and changedetection.io loads it when it starts: it can do whatever changedetection.io
can do, on the machine it runs on. Each package is read before it is added to this list, but a later
release of it is not read again. Its repository is linked, look at what you install.

## Adding yours

Write a plugin (the [OSINT processor](https://github.com/dgtlmoon/changedetection.io-osint-processor)
is one to read, with the tests and the PyPI release set up), publish it on pypi.org, then add it to
`plugins.yml` here with a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) has the steps.

## Licence

This list is Apache-2.0. Each plugin has its own licence, named in the list. The screenshots belong to
those who made them and are here with their permission.

# Privacy policy

This notice says what personal data the tgforge documentation site (tgforge.riadov.app) processes, why, for how long
and what your rights are, as Art. 13 of the General Data Protection Regulation (GDPR) requires.

## Controller

Riadov Systems Vladyslav Riadov<br>
ul. Jana Ostroroga 1a/28<br>
64-100 Leszno<br>
Polska

NIP: 6972395549<br>
REGON: 526790012<br>
Email: [support@riadov.systems](mailto:support@riadov.systems)

## What is processed

When your browser requests a page or a file of this site, the web server (nginx) writes one line to its access log:

- the IP address of your device, as Cloudflare passes it on, and the addresses of the request's `X-Forwarded-For`
  header;
- the time of the request;
- the request line: the method, the requested address and the protocol;
- the status and the size of the response;
- the referring page, if your browser sends one;
- your browser's user agent.

Apart from these log lines and the security records made from them (see below), nothing is collected. The site has no
accounts, forms, comments or advertising. No cookies are set, neither by the site nor by Cloudflare, and the site uses
no analytics or tracking. The fonts, scripts, styles and images all come from this site, so a modern browser makes no
requests to third parties. In a browser without `ResizeObserver` (one from before about 2020) the theme's script would
add a polyfill script from unpkg.com to the page, but the site's Content Security Policy allows scripts only from this
site, so the browser blocks it and sends no request to unpkg.com. The GitHub link in the footer and the links on this
page are ordinary links, followed only when you click them.

Your browser can only receive the pages if it sends its request, with its IP address; beyond that you provide no data.

## Stored in your browser

Your browser's `localStorage` keeps two settings, on your device only and never sent anywhere: the colour scheme, which
the theme stores on every visit (light or dark, following your system unless you switch it), and the language you pick
in the language switcher (the key `tgforge.language`), stored only when you pick one, so that the site opens in that
language next time. Picking English removes it. Clearing this site's data in your browser removes both.

## Purpose and legal basis

The access logs are kept to operate the site and keep it secure: to find and fix errors, and to detect and stop abuse
such as attacks and automated scanning. For that, fail2ban on the server reads the same access log and blocks an IP
address that sends scanning requests from the server's web ports for 7 days, recording the address in its own log and
in its ban database. The legal basis of both is Art. 6(1)(f) GDPR, the controller's legitimate interest in a site that
works and is secure. The logs are not used for marketing or profiling, and no decision with legal or similarly
significant effects is made about you by automated means (Art. 22 GDPR).

## Retention

The access logs are rotated daily and deleted after about 30 days (within 31 days). fail2ban's log is rotated and
deleted the same way; a record in its ban database is purged automatically, within 30 days of the ban.

## Recipients and processors

- Cloudflare, Inc. (USA): every request reaches the server through Cloudflare's network (Cloudflare Tunnel), so
  Cloudflare processes the request, with your IP address, to deliver it, as a processor under its
  [Data Processing Addendum](https://www.cloudflare.com/cloudflare-customer-dpa/).
- Contabo GmbH (Germany): provides the server (VPS), in a data centre in Germany, on which the site and its access
  logs are stored, as a processor under a data processing agreement (Art. 28 GDPR).

The data is not sold and not passed to anyone else, unless the law requires it.

## Transfers outside the EEA

The server and its logs are in Germany. Cloudflare's network runs worldwide and Cloudflare, Inc. is in the USA, so the
data of a request may be processed outside the European Economic Area. Cloudflare's Data Processing Addendum covers
these transfers by Cloudflare's certification under the EU–U.S. Data Privacy Framework (the European Commission's
adequacy decision) and, where that does not apply, by the EU Standard Contractual Clauses.

## Your rights

You have the right to access your data (Art. 15 GDPR), to have it rectified (Art. 16) or erased (Art. 17), to
restrict its processing (Art. 18). The right to
data portability (Art. 20) covers data processed on consent or a contract, so not these logs. To find your lines in
the logs, the controller needs the IP address you used and the approximate time of your visit.

**Right to object.** You may object at any time, on grounds relating to your particular situation, to the processing
of the logs under Art. 6(1)(f) GDPR; the controller then stops it unless it demonstrates compelling legitimate grounds
that override your interests, rights and freedoms, or the processing is needed for legal claims (Art. 21(1)).

You also have the right to lodge a complaint with a supervisory authority, in Poland the President of the Personal Data
Protection Office (Prezes Urzędu Ochrony Danych Osobowych), ul. Stawki 2, 00-193 Warszawa,
[uodo.gov.pl](https://uodo.gov.pl/), or the supervisory authority of the EU or EEA member state where you live, work or
where the alleged infringement took place (Art. 77).

## Contact

For any question about your data or this policy, write to [support@riadov.systems](mailto:support@riadov.systems).

## Version

This version: 17 December 2026.

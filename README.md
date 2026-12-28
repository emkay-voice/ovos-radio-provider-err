# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-err/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> ERR radio, Estonia

Estonia's public radio, ERR, for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): the stations with their programmes, a week
ahead, and recordings from years back. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the stations play without it.

This is an alpha. It is not made or approved by ERR.

## Examples

- "Play Vikerraadio", "play Klassikaraadio"
- "What is on Raadio 4?", "when is Vikerhommik on the radio?"
- "Play the latest episode of Rahva teenrid", "play Rahva teenrid from the 19th of December"

## The stations

Vikerraadio, Raadio 2, Klassikaraadio, Raadio 4 (in Russian) and Raadio Tallinn are there at once. The streams with music only (R2 Chill,
Eesti, Pop, Rap, Rock and Alt, Klara Klassika, Jazz, Nostalgia and Meditatsioon, and R4 Retro) are found by searching for them in the
control panel under *Library → Radio*. They have no programmes.

## Who is behind it

Eesti Rahvusringhääling is Estonia's public broadcaster, paid for over the state's budget.

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

## You turn it on yourself

[ERR's terms](https://info.err.ee/982667/kasutustingimused-ja-kommenteerimine) (in Estonian) allow copying for personal, non-commercial use. Anything else needs ERR's permission. They don't mention
programmes like this one. The programme times come from the open API behind ERR's own radio site, which needs no key.

The provider is off until you have read that and turned it on. It

- reads one answer for each day, with every station in it,
- asks ERR's archive when you ask for a programme that has been, and leaves alone what is locked or only for Estonia,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from ERR's own addresses. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `err` in `accepted`. It has no other settings.

First read [ERR's terms](https://info.err.ee/982667/kasutustingimused-ja-kommenteerimine) and [You turn it on yourself](#you-turn-it-on-yourself)
above. Turning it on means you have read and accept them:

```json
{
  "accepted": ["err"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

The programmes can't be read by other web pages. In Emkay in a browser the stations can be played, and the programmes are borrowed from the
radio skill in the house, when you have an Emkay Home.

## Languages

The programmes' names are ERR's own, in Estonian and Russian. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #estonia #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-err/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. The programmes and their names belong to ERR.

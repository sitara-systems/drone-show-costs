# Methodology

## Sourcing rules

- **Public sources only.** Every row carries a link to council minutes,
  a Legistar record, a procurement tender, or news reporting that quotes
  the figure directly. Nothing is estimated or reconstructed.
- **Contract vs. estimate vs. study, always labeled.** The `qualifier`
  column distinguishes: a signed contract; a contract later terminated
  (Ocala's renewal, after a separate safety incident); a combined-scope
  contract (Destin's drone+fireworks package); a jointly-funded contract
  (Metamora); a contract whose reported cost moved across coverage before
  settling (Shellharbour); a partial grant that covers only part of the
  total cost (Culver City); a public procurement tender award band
  (Coventry, UK); a reported estimate that is not yet a signed contract
  (Long Beach); and one market-study context row that is not an
  individual transaction (SPH Engineering).
- **Cross-referencing against The Fleet Operator Directory is part of the
  sourcing playbook, not a one-time pass.** Six rows (Sterling Heights MI,
  SeaTac WA, Eden Prairie MN, Flagstaff AZ, Sunnyvale CA, South Pasadena
  CA) were found by searching for additional public contracts under the
  names of operators already verified for the directory — a faster path
  to real rows than searching blind. Worth repeating each quarterly
  refresh as the directory's own roster grows.
- **Bid pricing, not yet awarded, is labeled and left numerically blank
  rather than guessed at.** South Pasadena, CA submitted three priced
  fleet-size tiers (150/$45,000, 350/$105,000, 500/$150,000 — all three
  price out to exactly $300/drone) as part of a procurement process with
  no confirmed award outcome; `fleet_size` and `amount_usd` are empty,
  with the tiers recorded in `notes`.
- **Rows without a citable primary source were dropped, not padded in.**
  Additional shows surfaced during research — Poulsbo WA, Park City UT,
  Tucson AZ, SeaWorld San Diego, Vivid Sydney, Blackpool's Stanley Park
  centenary, El Mirage AZ, the Alameda County Fair, and Provo's "Stadium
  of Fire" — either lacked a disclosed dollar figure specific to the
  drone show, or the only figure found was for a different scope entirely
  (e.g. Blackpool's £500,000 figure is for park restoration broadly, not
  the show itself). None are included.

## Per-drone cost

Computed as `amount ÷ fleet_size`, rounded to the nearest $10, only where
both are a clean disclosed number for a single show. Left as `—` for:

- Combined-scope contracts (Destin)
- Partial grants rather than full contract value (Culver City, and
  implicitly Metamora's jointly-funded total)
- Undisclosed fleet size (Destin, Culver City, Metamora, Coventry)
- A cost figure that moved across multiple reports before settling
  (Shellharbour)
- Ambiguous fleet-size ranges across a multi-year renewal (Ocala's
  2-year renewal, which planned 300→600 drones)

Non-USD rows (Shellharbour in AUD, Coventry in GBP) are kept as non-US
comparables and never mixed into a USD-only average.

## Indoor/outdoor scope

Every row is an outdoor drone light show. Indoor operated aerial effects
are priced on an entirely different basis — see Sitara Skies' own
operated aerial effects pricing, not this record.

## Refresh

Reviewed quarterly: links re-verified, new rows added via the same
sourcing playbook (municipal agenda/minutes platforms, local news
searches, procurement portals), the last-updated stamp bumped.

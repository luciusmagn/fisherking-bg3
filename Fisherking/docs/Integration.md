# Joining the rule model to BG3

## Working contract

Use one authoritative table per character. The engine class rank and learned hexes are inputs. Do not accept a replacement build snapshot from the client. Never pass an unverified network table into the internal effects, rest, target, burn or crossing helpers. Use a whitelisted ingress decoder with bounded strings and bounded arrays before copying any untrusted table.

Load the generated catalogue once in each context and build the pure modules with it. These calls run in standard Lua from the kit root.

```lua
local D = dofile('lua/Catalogue.lua')
local C = dofile('lua/Court.lua')(D)
local A = dofile('lua/Actions.lua')(D,C)
local s = assert(C.new(D.presets[3]))
local proposal = {war=3, spear=1, evil=2, land=1, staff=0, regal=0}
local host = {authorized=true, able=true, own=true, combat=true,
              turn='combat-4/round-2/actor-7/turn-1', bonus=true}
local nextState,cost = C.move(s, s.rev, proposal, host)
assert(nextState and cost == 'bonus')
local before = A.spear(s, {prof=3,cha=4}, false)
local after = A.spear(nextState, {prof=3,cha=4}, false)
assert(before.flat == 7 and after.flat == 5)
local remove,add = C.diff(s, nextState)
assert(#remove == 2 and #add == 2)
```

In a Script Extender project, place the generated Lua files under the module's ScriptExtender/Lua directory. Use the documented Ext.Require during bootstrap in place of dofile. Use a real unique mod UUID. Validate the installed extender's documented feature set before choosing RequiredVersion. A minimal shared registration, adapted from the [API guide](https://github.com/Norbyte/bg3se/blob/main/Docs/API.md), would be

```lua
Ext.Vars.RegisterUserVariable("FK_Court_v1", {
    Server = true, Client = true, Persistent = true,
    WriteableOnServer = true, WriteableOnClient = false,
    SyncToClient = true, SyncToServer = false
})
local orders = Ext.Net.CreateChannel(ModuleUUID, "CourtOrders")
```

Register the variable before using loaded data, using identical settings on client and server. The server alone assigns a new record to the entity variable after payment. Create channels in both contexts. Pass the server-provided sender to an ownership lookup. An actor GUID only identifies the intended character.

## Reducer semantics

- `C.new(build, fresh)` copies a trusted known-valid build. Use true for an open first-day window. An ordinary preset is sealed by default. Populate actual known picks from the server. Use a full rest to reopen.
- `C.validate(s)` returns a derived summary or nil and a reason. The reference enforces ordered picks, slot uniqueness, legal peerless shape, required household features, exact shaping count, caps, budget and option enums. It expects canonical string keys.
- `C.prepare(s, rev, build, ctx)` replaces the day's selections only. It cannot change rank, known hexes or the charges ledger. Sanitise input to the declared fields before calling it. Close an unused window on first combat, limited power or allocation at the adapter boundary.
- `C.move(s, rev, amounts, ctx)` expects every active recipient including zeros and household rows. The caller derives context. Set timed for manually timed exploration and blocked for forced states. Use a unique turn string with a combat identity and actual actor turn serial. The function proposes a new state plus cost. It never directly spends a game resource.
- `C.swap` performs the one same-chakra Prerogative replacement. The returned action payment must clear the same transaction protocol. It cannot insert or evict Peerless Hex.
- `C.rest(s,'short')` clears burn. A full rest also clears target locks, spent markers and the daily seal. Key distinct cooldowns not in the reference by owner and stable base ID. Clear the appropriate external ledgers at the same event. Rest callbacks can fire in more than one context. Deduplicate them using the server rest epoch.
- `C.target` records a basic single-target attempt on valid resolution. A low repeat burns reserve in its candidate state. Ask before committing it. A major hex uses a separate native charge. `C.burn` is an internal primitive for one or two points, never an exposed request.
- `A.save` assumes the caller has computed the strongest applicable external Fisherking penalty for this exact save. Feed 0 when Suffer uses a different ability or the foe stands outside it. Treat effectiveDC as analytics only. Use either the real roll penalty plus dc, or one combined DC adjustment, never both.
- `A.land`, `A.spear`, `A.annex` and `A.war` return calculation results. Validate target, resource, source state and range first. Decide misses, saves, immunity, rolls, surfaces and creation of a hound in native code or the adapter.
- `A.cross` returns mutually exclusive candidate states, one for the first payload and one for both. Commit a single result once the host knows how many resolved. Never commit one followed by both. Supply a globally unique combat and round token, and the same stationary owner position for both segment distances. Segment both endpoints outside when a path passes entirely through the circle. An intermediate inside sample is required. Suppress teleport and forced movement events.
- `C.diff` outputs semantic recipient keys for a back end to translate. They are not existing status IDs. Re-evaluate the derived staff range on a Land update even when the staff key is unchanged. Do the same for any aura recipients or source-wide eligibility. Resolve conflicts per target, independent of action order.

## Native scaffold

The logical build target is a private PC project under its own module folder. Use the generated ClassDescriptions and Progressions folders inside the project's Public tree, and the Passive file inside its Stats/Generated/Data tree. Move and compile the English XML separately under the localisation structure. No game files need to be overwritten. Reference [Larian's guide](https://docs.baldursgate3.game/Adding_Classes_and_Subclasses) and the [community LSX guide](https://bg3.community/Tutorials/Classes/Basic-Class-Creation).

The generated table has one primary row per Fisherking rank and a second level-one multiclass entry. Stable UUIDv5 values keep the class and table linked. Each row grants a hidden rank marker. The rank 1 multiclass row omits saves. The shell sets ability fields and HP, feat flags and basic proficiencies. XML validation only proves structure, not game acceptance. Compare ability enum 6 with Charisma and the schema version with a fresh local export before publishing.

The remaining required work is the project metadata, pose and initial kit, skills, one-time learned hex selectors, fallback valid shaping state, actual native actions and status definitions, icons and visual references, compiled localisation, Lua bootstraps, target selection and saves, UI events, resource debit protocol and lifecycle handling. Avoid importing the scaffold as a complete mod. Its hidden passives alone cannot run a class.

## Test order

1. Test the F1 and F3 slice with no other gameplay mods. Use a new character, hireling and respec. Verify absence of free player turns and ability to reach the next rank.
2. With the chosen [level cap provider](https://www.nexusmods.com/baldursgate3/mods/377), level continuously through 12 to 13, 14 to 15 and 19 to 20. Use no optional feat patch until the baseline works. Compare XP values before and after the class is enabled.
3. Enforce all checks on the host. A stale allocation must leave both the old court and the bonus action untouched. Test controller changes between two party members, two owners, split initiative and reconnection.
4. Debug with one line per operation containing schema, actor, old/new revisions, round identity, old/new free and burned counts, reason and cost. A duplicate request reuses the same receipt. Dropping pending local UI state cannot reset the paid turn token.

The reference source intentionally leaves game integration work identifiable. No function in this kit debits a live character or registers a playable class.

## Persistent household in 0.2

Construct H with `local H = dofile('lua/Household.lua')(C,A)` for the offline harness. H.inspect takes the court state and a trusted context with the current Charisma modifier and a distances table keyed by eligible party GUID. Exclude absent or cross-region actors. Re-evaluate the derived view on movement, rank changes, redistribution, character ability changes, suppression, rest, region transition and load. A missing target pauses an assignment. A release removes it.

H.issue returns a proposed next state and an order effect. Validate that the selected target is willing and eligible, and that resolving the action is useful, before accepting it. Process owner-specific commands on the server in revision order. Use the returned effect to operate the game, then commit exactly once. Preserve roster order, occupied office turns, dismissal, disguise, light and flash cooldown in the entity variable. Use one visual per occupied assignment and a shared retinue effect at the sovereign for spare attendants. Avoid pathfinding, initiative and combat targeting on the cosmetic actors. Hide models independently from gameplay if the area is crowded.

The action and household tests are offline. Applying a status, exposing a button, registering a follower, modifying a save, producing a PAK and controlling the game are separate tasks for the local integration.

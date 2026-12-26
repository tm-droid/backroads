--!strict
-- Loads and saves each player's profile. One server at a time may hold a save, so nothing is copied or lost.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Profile = require(ReplicatedStorage.Shared.Jobs.Profile)

local Saves = {}
local HOLD = 600 -- seconds before a crashed server's hold runs out
local EVERY = 120
-- by: this visit's own name, so that not even the same server mixes up two visits of one player
type Entry = { key: string, profile: Profile.Profile, keep: boolean, by: string, leaving: boolean }
local held: { [Player]: Entry } = {}

local store: DataStore? = nil
do
	-- Fails in a place that has never been published: play without saving
	local ok, found = pcall(function()
		return DataStoreService:GetDataStore("Backroads1")
	end)
	store = if ok then found else nil
end

local function key(player: Player): string
	return "p" .. player.UserId
end

local function write(entry: Entry, release: boolean): boolean
	local ok, err = pcall(function()
		(store :: DataStore):UpdateAsync(entry.key, function(old: any)
			-- Only while it is still ours: another visit may have taken it over, or let it go
			if type(old) == "table" and old.by ~= entry.by then
				return nil
			end
			return {
				data = entry.profile,
				by = if release then nil else entry.by,
				at = os.time(),
			}
		end)
	end)
	if not ok then
		warn("save failed for " .. entry.key .. ": " .. tostring(err))
	end
	return ok
end

-- Waits for the save. The second value is false if this visit will not be saved.
function Saves.load(player: Player): (Profile.Profile, boolean)
	local raw, got = nil, false
	local by = HttpService:GenerateGUID(false)
	if store then
		for try = 1, 9 do
			local busy = false
			local ok = pcall(function()
				(store :: DataStore):UpdateAsync(key(player), function(old: any)
					busy = type(old) == "table"
						and old.by ~= nil
						and old.by ~= by
						and os.time() - (old.at or 0) < HOLD
					if busy then
						return nil
					end
					raw = if type(old) == "table" then old.data else nil
					return { data = raw, by = by, at = os.time() }
				end)
			end)
			if ok and not busy then
				got = true
				break
			end
			if player.Parent == nil then
				break
			end
			task.wait(math.min(try * 2, 8))
		end
	end
	local profile = Profile.read(raw)
	-- Never write over a save we could not read
	held[player] = { key = key(player), profile = profile, keep = got, by = by, leaving = false }
	return profile, got
end

function Saves.leave(player: Player)
	local entry = held[player]
	if not entry or entry.leaving then
		return
	end
	entry.leaving = true
	if entry.keep and store then
		for try = 1, 4 do
			if write(entry, true) then
				break
			end
			task.wait(try * 1.5)
		end
	end
	held[player] = nil
end

task.spawn(function()
	while true do
		task.wait(EVERY)
		for _, entry in held do
			if entry.keep and store and not entry.leaving then
				task.spawn(write, entry, false)
			end
		end
	end
end)

-- The last player out has already left the list of players, but their save may still be on its way
game:BindToClose(function()
	for player in held do
		task.spawn(Saves.leave, player)
	end
	local stop = os.clock() + 27
	while next(held) ~= nil and os.clock() < stop do
		task.wait(0.1)
	end
end)

return Saves

--!strict
-- Corbin County: everything about the map, worked out once from the short lists in Network and Places.
-- County.load() gives roads, junctions, plots and ground. Scenery, signs and lanes are made when first asked for.
local Junctions = require(script.Junctions)
local Land = require(script.Land)
local Lanes = require(script.Lanes)
local Network = require(script.Network)
local Roads = require(script.Roads)
local Scenery = require(script.Scenery)
local Signs = require(script.Signs)
local Sites = require(script.Sites)
local Terrain = require(script.Terrain)

export type Data = {
	name: string,
	town: string,
	half: number,
	roads: { Roads.Road }, -- public roads
	drives: { Roads.Road },
	byId: { [string]: Roads.Road },
	legs: { Junctions.Leg }, -- where public roads join
	mouths: { Junctions.Leg }, -- where driveways join
	zones: { Junctions.Zone },
	sites: { Sites.Site },
	model: Terrain.Model,
	height: (x: number, z: number) -> number,
	material: (x: number, z: number, height: number?, slope: number?) -> string,
	water: (x: number, z: number) -> number?,
}

local County = {}
local REACH = 130 -- how far from a road its banks can run

local function make(): Data
	local roads: { Roads.Road }, byId: { [string]: Roads.Road } = {}, {}
	for _, entry in Network do
		local r = Roads.build(entry, byId, Network)
		table.insert(roads, r)
		byId[r.id] = r
	end
	Roads.joinRamps(roads)
	Sites.widen(byId)
	local legs = Junctions.all(roads)
	local zones: { Junctions.Zone } = {}
	for _, leg in legs do
		if leg.zone then
			table.insert(zones, leg.zone)
		end
	end
	local sites = Sites.build(byId, Roads.index(roads, REACH), zones)
	local drives = Sites.driveways(sites)
	local both = table.clone(roads)
	table.move(drives, 1, #drives, #both + 1, both)
	local model = Terrain.model(Roads.index(both, REACH), sites, legs)
	return {
		name = "Corbin County",
		town = "Pell Falls",
		half = Land.HALF,
		roads = roads,
		drives = drives,
		byId = byId,
		legs = legs,
		mouths = Junctions.all(drives),
		zones = zones,
		sites = sites,
		model = model,
		height = function(x, z)
			return Terrain.height(model, x, z)
		end,
		material = function(x, z, height, slope)
			return Terrain.material(model, x, z, height, slope)
		end,
		water = Land.water,
	}
end

local function once<T>(fn: () -> T): () -> T
	local value: T? = nil
	return function(): T
		if value == nil then
			value = fn()
		end
		return value :: T
	end
end

County.load = once(make)
local planted = once(function()
	return Scenery.build(County.load())
end)
County.signs = once(function()
	return Signs.build(County.load(), planted().poles)
end)
County.scenery = once(function()
	return Scenery.trim(planted(), County.signs())
end)
County.lanes = once(function()
	return Lanes.build(County.load())
end)

return County

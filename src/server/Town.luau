--!strict
-- Real buildings in place of the plain blocks from tools/county.luau, for every kind that has a model ("B_" + kind).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local County = require(ReplicatedStorage.Shared.County)
local Models = require(ReplicatedStorage.Shared.Models)
local Rng = require(ReplicatedStorage.Shared.County.Rng)

local Town = {}
local rgb = Color3.fromRGB
-- Clapboard, as houses here are painted: mostly white, then the quiet colours, and a few that have gone their own way
local WALLS = {
	{ rgb(232, 230, 221), 0.42 },
	{ rgb(224, 212, 176), 0.12 },
	{ rgb(176, 186, 190), 0.11 },
	{ rgb(196, 200, 180), 0.09 },
	{ rgb(212, 196, 166), 0.08 },
	{ rgb(150, 164, 150), 0.06 },
	{ rgb(128, 142, 156), 0.05 },
	{ rgb(132, 58, 48), 0.04 },
	{ rgb(222, 206, 128), 0.03 },
}
local ROOFS = {
	{ rgb(132, 128, 126), 0.4 },
	{ rgb(108, 106, 108), 0.25 },
	{ rgb(134, 116, 100), 0.2 },
	{ rgb(104, 116, 108), 0.08 },
	{ rgb(136, 92, 80), 0.07 },
}
local HOMES = {
	farmhouse = true,
	village_house = true,
	cape_house = true,
	ranch_house = true,
	camp = true,
	trailer_home = true,
}
local GLOWS = { WindowLit = true, LampWarm = true, CurtainLit = true, SignLit = true }

local function pick(list: { { any } }, roll: number): Color3
	for _, item in list do
		roll -= item[2]
		if roll < 0 then
			return item[1]
		end
	end
	return list[1][1]
end

-- Places whose building carries their own name; the rest are named after their kind
local OWN = {
	hardware = "shopfront_a",
	pharmacy = "shopfront_b",
	barber = "shopfront_c",
	tavern = "shopfront_d",
	fire_2 = "fire_hall_2",
}
local function modelFor(kind: string, site: string): string
	local own = OWN[site]
	if own and string.find(own, kind, 1, true) == 1 then
		return "B_" .. own
	end
	return "B_" .. (if kind == "shopfront" then "shop_" .. site else kind)
end

function Town.build(): string
	local data = ServerStorage:FindFirstChild("ModelData")
	local standing: { [string]: boolean } = {}
	local home = Instance.new("Folder")
	home.Name = "Town"
	home.Parent = workspace
	local count = 0
	for _, site in County.load().sites do
		for i, b in site.buildings do
			local name = modelFor(b.kind, site.id)
			local source = if data and not data:FindFirstChild(name) then nil else Models.get(name)
			if source then
				standing[b.kind] = true
				local new = source:Clone()
				local roll = Rng.even(math.floor(b.x), math.floor(b.z), 3)
				local wall, roof =
					pick(WALLS, roll), pick(ROOFS, Rng.even(math.floor(b.x), math.floor(b.z), 4))
				for _, part in new:GetDescendants() do
					if part:IsA("BasePart") then
						if HOMES[b.kind] and part.Name == "Wall" then
							part.Color = wall
						elseif HOMES[b.kind] and part.Name == "Roof" then
							part.Color = roof
						elseif GLOWS[part.Name] then
							part:SetAttribute(
								"Late",
								if HOMES[b.kind]
									then Rng.even(math.floor(b.x), math.floor(b.z), 5)
									else -1
							)
							part:AddTag("Glow")
						end
					end
				end
				-- Models face +Z; b.fx, b.fz points out of the front door
				local at = Vector3.new(b.x, b.y, b.z)
				local cf = CFrame.lookAt(at, at - Vector3.new(b.fx, 0, b.fz))
				new.Name = b.kind
				new.WorldPivot = CFrame.new()
				new:PivotTo(cf)
				new.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
				new:SetAttribute("Site", site.id)
				new:SetAttribute("Address", if i == 1 then site.address else nil)
				new.Parent = home
				count += 1
				if count % 6 == 0 then
					task.wait()
				end
			end
		end
	end
	local blocks = workspace:FindFirstChild("County")
		and workspace.County:FindFirstChild("Buildings")
	if blocks then
		for _, m in blocks:GetChildren() do
			if standing[m.Name] then
				m:Destroy()
			end
		end
	end
	return ("%d buildings"):format(count)
end

return Town

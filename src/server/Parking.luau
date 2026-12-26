--!strict
-- Chooses a car for every parking place in County.Parked and makes it solid. client/Parking.luau draws them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage.Shared
local County = require(Shared.County)
local Models = require(Shared.Models)
local Paints = require(Shared.Paints)
local ParkedCars = require(Shared.County.Parked)
local Rig = require(Shared.Drive.Rig)

local Parking = {}
-- How common each vehicle is, for people at home or shopping, and at places of work
local CARS = { { "Sedan", 0.42 }, { "Hatchback", 0.3 }, { "Pickup", 0.23 }, { "Van", 0.05 } }
local WORK = { { "Pickup", 0.5 }, { "Van", 0.22 }, { "Sedan", 0.18 }, { "Hatchback", 0.1 } }

function Parking.build(): string
	local function ready(kind: string): boolean
		return Models.has(kind .. "Low")
	end
	local function choose(list: { { any } }, roll: number): string?
		local total = 0
		for _, item in list do
			total += if ready(item[1]) then item[2] else 0
		end
		roll *= total
		for _, item in list do
			if ready(item[1]) then
				roll -= item[2]
				if roll <= 0 then
					return item[1]
				end
			end
		end
		return nil
	end
	local home = Instance.new("Folder")
	home.Name = "Parked"
	home.Parent = workspace
	local count = 0
	for _, place in ParkedCars.list(County.load()) do
		local kind = choose(if place.big then WORK else CARS, place.kind)
		if not kind then
			continue
		end
		local new = Instance.new("Model")
		local paint = Paints[place.paint]
		local at = CFrame.lookAlong(
			Vector3.new(place.x, place.y, place.z),
			Vector3.new(place.hx, 0, place.hz)
		)
		new.Name = kind
		-- What other cars run into: the same boxes the driven ones have
		for _, box in Rig.Layouts[kind].hull do
			local solid = Instance.new("Part")
			solid.Name, solid.Anchored, solid.Transparency = "Solid", true, 1
			solid.CanTouch, solid.CanQuery, solid.CastShadow = false, false, false
			solid.Size = Rig.size(box.size)
			solid.CFrame = at * CFrame.new(Rig.point(box.at))
			solid.Parent = new
		end
		new.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		new:SetAttribute("At", at)
		new:SetAttribute("Colour", paint)
		new.Parent = home
		count += 1
		if count % 6 == 0 then
			task.wait()
		end
	end
	return ("%d parked cars"):format(count)
end

return Parking

--!strict
-- The vehicles other people drive. The place in this list is the number sent over the network, so only add at the end.
local Specs = require(script.Parent.Drive.Specs)

export type Kind = {
	name: string,
	share: number, -- how common
	long: number, -- metres, as are the rest
	wide: number,
	high: number,
	base: number, -- between the axles
	radius: number, -- tyre
	school: boolean?, -- stops at houses, and everyone stops for it
	hours: { { number } }?, -- only out between these hours
	top: number, -- engine speed just before it changes up
}
local function own(name: string, share: number, long: number, wide: number, high: number): Kind
	local spec = Specs[name]
	return {
		name = name,
		share = share,
		long = long,
		wide = wide,
		high = high,
		base = spec.wheelbase,
		radius = spec.radius,
		top = 2550,
	}
end

local Fleet: { Kind } = {
	own("Sedan", 0.36, 4.6, 1.7, 1.4),
	own("Pickup", 0.26, 5.3, 1.9, 1.75),
	own("Hatchback", 0.24, 3.9, 1.6, 1.4),
	own("Van", 0.14, 5.6, 1.9, 2.0),
	{
		name = "Bus",
		school = true,
		share = 0.12,
		long = 10.7,
		wide = 2.4,
		high = 3.05,
		base = 6.5,
		radius = 0.49,
		hours = { { 6.5, 9 }, { 14, 16.5 } }, -- to school and home again
		top = 2300,
	},
	{
		name = "BoxTruck",
		share = 0.08,
		long = 7.3,
		wide = 2.3,
		high = 3.35,
		base = 4.2,
		radius = 0.42,
		hours = { { 6, 18.5 } },
		top = 2350,
	},
}

return Fleet

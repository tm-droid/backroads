--!strict
-- Road types: sizes in studs (1 stud = 0.28 m), speeds in mph, slopes as a ratio.
-- Values follow normal US rural and town road design.
export type Class = {
	lanes: number, -- each way (a ramp has one lane in total)
	lane: number,
	shoulder: number, -- paved, outside the edge line; on a main street this is the parking lane
	gravel: number, -- loose edge outside the tarmac
	walk: number, -- raised pavement for walking
	ditch: number, -- depth
	grade: number, -- steepest allowed
	bank: number, -- most banking allowed in a bend
	limit: number, -- usual speed limit
	surface: "asphalt" | "gravel",
	smooth: number, -- how much the road irons out the land, in studs
}

local MPH = 0.44704 / 0.28 -- studs per second
local GRAVITY = 9.81 / 0.28

local Classes = {
	MPH = MPH,
	GRAVITY = GRAVITY,
	CROWN = 0.02,
	list = {
		highway = {
			lanes = 2,
			lane = 12.5,
			shoulder = 9,
			gravel = 4,
			walk = 0,
			ditch = 3,
			grade = 0.05,
			bank = 0.06,
			limit = 55,
			surface = "asphalt",
			smooth = 190,
		},
		ramp = {
			lanes = 1,
			lane = 8,
			shoulder = 5,
			gravel = 3,
			walk = 0,
			ditch = 2,
			grade = 0.08,
			bank = 0.06,
			limit = 35,
			surface = "asphalt",
			smooth = 70,
		},
		state = {
			lanes = 1,
			lane = 12,
			shoulder = 7,
			gravel = 4,
			walk = 0,
			ditch = 2.8,
			grade = 0.07,
			bank = 0.06,
			limit = 55,
			surface = "asphalt",
			smooth = 130,
		},
		county = {
			lanes = 1,
			lane = 11.2,
			shoulder = 1,
			gravel = 4.4,
			walk = 0,
			ditch = 2.6,
			grade = 0.09,
			bank = 0.06,
			limit = 45,
			surface = "asphalt",
			smooth = 85,
		},
		main = {
			lanes = 1,
			lane = 11.5,
			shoulder = 8.5,
			gravel = 0,
			walk = 13,
			ditch = 0,
			grade = 0.06,
			bank = 0,
			limit = 30,
			surface = "asphalt",
			smooth = 130,
		},
		street = {
			lanes = 1,
			lane = 11,
			shoulder = 1,
			gravel = 0,
			walk = 7,
			ditch = 0,
			grade = 0.08,
			bank = 0,
			limit = 30,
			surface = "asphalt",
			smooth = 85,
		},
		lane = {
			lanes = 1,
			lane = 8.5,
			shoulder = 0,
			gravel = 1.6,
			walk = 0,
			ditch = 1.6,
			grade = 0.12,
			bank = 0.03,
			limit = 25,
			surface = "gravel",
			smooth = 45,
		},
		drive = {
			lanes = 1,
			lane = 6,
			shoulder = 0,
			gravel = 0,
			walk = 0,
			ditch = 0,
			grade = 0.16,
			bank = 0,
			limit = 10,
			surface = "gravel",
			smooth = 20,
		},
	} :: { [string]: Class },
}

local function byspeed(list: { { number } }): (number) -> number
	return function(mph: number): number
		for i = 2, #list do
			local a, b = list[i - 1], list[i]
			if mph <= b[1] then
				return a[2] + (b[2] - a[2]) * math.max(0, (mph - a[1]) / (b[1] - a[1]))
			end
		end
		return list[#list][2]
	end
end

-- Side grip that road designers count on: far below what tyres can do, so a bend feels easy at the limit.
Classes.sideGrip = byspeed({
	{ 10, 0.38 },
	{ 15, 0.32 },
	{ 20, 0.27 },
	{ 25, 0.23 },
	{ 30, 0.20 },
	{ 35, 0.18 },
	{ 40, 0.16 },
	{ 45, 0.15 },
	{ 50, 0.14 },
	{ 55, 0.13 },
	{ 60, 0.12 },
})
-- Feet of road per 1% change of slope over a hilltop, so the driver can see far enough to stop.
Classes.crest = byspeed({
	{ 10, 2 },
	{ 15, 3 },
	{ 20, 7 },
	{ 25, 12 },
	{ 30, 19 },
	{ 35, 29 },
	{ 40, 44 },
	{ 45, 61 },
	{ 50, 84 },
	{ 55, 114 },
})

-- Tightest bend for a speed, in studs.
function Classes.minRadius(mph: number, bank: number): number
	return (mph * MPH) ^ 2 / (GRAVITY * (bank + Classes.sideGrip(mph)))
end

-- Height of a driver's eye, and of the part of a car they must see: 1.08 m.
Classes.EYE = 3.86

-- Most bending of the height line (change of slope per stud) for a speed.
function Classes.maxBend(mph: number): number
	return 0.01 / (Classes.crest(mph) * 0.3048 / 0.28)
end

-- How far a driver waiting at a stop line must see along the road being joined: 7.5 seconds of traffic.
function Classes.sightDistance(mph: number): number
	return mph * MPH * 7.5
end

return Classes

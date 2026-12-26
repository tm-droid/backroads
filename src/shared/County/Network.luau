--!strict
-- Every road, as the points where its straights would meet and the radius of the bend at each.
-- x is east, z is south. Roads come after the roads they join. The first and last point of a road
-- that joins another is moved onto that road's centre line.
export type Point = { number } -- x, z, bend radius
export type Section = { near: { number }?, class: string, name: string, limit: number }
export type Bridge = { near: { number }, length: number, kind: string, name: string, over: string }
export type Entry = {
	id: string,
	points: { Point },
	sections: { Section }, -- the first starts at the start; each later one at the point nearest `near`
	from: string?, -- joins this road at its start / end
	to: string?,
	merge: ("start" | "end")?, -- a ramp that peels off or joins alongside
	bridges: { Bridge }?,
	control: ("stop" | "signal")?,
	radius: number?, -- corner radius where it joins
	bulb: boolean?, -- ends in a turning circle
}

local WEST = -2000 -- the straight of the bypass
local LANE = 47 -- ramp centre line from the bypass centre line

return {
	{
		id = "r412",
		points = {
			{ -120, 3720 },
			{ -120, 2700, 1500 },
			{ 230, 1750, 1500 },
			{ 80, 850, 1500 },
			{ 80, -900, 1300 },
			{ -250, -1950, 1500 },
			{ -100, -2950, 1600 },
			{ -100, -3720 },
		},
		sections = {
			{ class = "state", name = "Route 412", limit = 55 },
			{ near = { 110, 1040 }, class = "state", name = "South Main Street", limit = 40 },
			{ near = { 80, 700 }, class = "main", name = "Main Street", limit = 30 },
			{ near = { 80, -520 }, class = "state", name = "North Main Street", limit = 40 },
			{ near = { 0, -1150 }, class = "state", name = "Route 412", limit = 55 },
		},
	},
	{
		id = "bypass",
		from = "r412",
		to = "r412",
		control = "signal",
		radius = 60,
		points = {
			{ -250, -1950 },
			{ WEST, -2050, 1200 },
			{ WEST, 1300, 1200 },
			{ -1300, 2250, 1200 },
			{ 200, 1960 },
		},
		sections = { { class = "highway", name = "Pell Falls Bypass", limit = 55 } },
		bridges = {
			{
				near = { -820, -1980 },
				length = 190,
				kind = "girder",
				name = "North Vanner Bridge",
				over = "river",
			},
			{
				near = { -700, 2140 },
				length = 190,
				kind = "girder",
				name = "South Vanner Bridge",
				over = "river",
			},
		},
	},
	{
		id = "cr14",
		from = "r412",
		to = "r412",
		points = {
			{ 80, 60 },
			{ -1000, 60, 1200 },
			{ -1500, 0, 1200 },
			{ -2660, 30, 720 },
			{ -3080, -900, 1100 },
			{ -2960, -1850, 760 },
			{ -2350, -2500, 760 },
			{ -1700, -2760, 900 },
			{ -1120, -3180, 720 },
			{ -100, -3180 },
		},
		sections = {
			{ class = "street", name = "Mill Street", limit = 30 },
			{ near = { -900, 60 }, class = "county", name = "County Road 14", limit = 40 },
			{ near = { -2560, 0 }, class = "county", name = "Hollow Road", limit = 45 },
			{ near = { -1150, -3040 }, class = "county", name = "Covered Bridge Road", limit = 30 },
		},
		bridges = {
			{
				near = { -460, 60 },
				length = 170,
				kind = "truss",
				name = "Mill Street Bridge",
				over = "river",
			},
			{
				near = { WEST, 12 },
				length = 150,
				kind = "overpass",
				name = "County Road 14 Overpass",
				over = "bypass",
			},
			{
				near = { -800, -3180 },
				length = 140,
				kind = "covered",
				name = "Dyer Covered Bridge",
				over = "river",
			},
		},
	},
	{
		id = "cr9",
		from = "r412",
		to = "r412",
		points = {
			{ 80, -200 },
			{ 610, -200, 450 },
			{ 1090, -480, 392 },
			{ 1440, -150, 420 },
			{ 1840, 40, 420 },
			{ 2110, 640, 520 },
			{ 2060, 1450, 900 },
			{ 2190, 2230, 720 },
			{ 1500, 2860, 720 },
			{ 640, 2690, 1000 },
			{ -120, 2850 },
		},
		sections = {
			{ class = "street", name = "Elm Street", limit = 30 },
			{ near = { 530, -200 }, class = "county", name = "Tabor Hill Road", limit = 35 },
			{ near = { 2100, 860 }, class = "county", name = "Lake Road", limit = 45 },
		},
	},
	{
		id = "cr23",
		from = "cr9",
		to = "r412",
		points = {
			{ 1240, -320 },
			{ 1500, -640, 420 },
			{ 1500, -1500, 900 },
			{ 1700, -2380, 600 },
			{ 900, -2700, 900 },
			{ -150, -2560 },
		},
		sections = {
			{ class = "county", name = "Dyer Road", limit = 35 },
			{ near = { 1500, -1050 }, class = "county", name = "Dyer Road", limit = 45 },
			{ near = { 1520, -1640 }, class = "county", name = "Dyer Road", limit = 35 },
			{ near = { 1080, -2640 }, class = "county", name = "County Road 23", limit = 45 },
		},
	},
	{
		id = "church_st",
		from = "cr9",
		bulb = true,
		points = { { 470, -200 }, { 470, 270, 240 }, { 700, 540, 240 }, { 800, 880 } },
		sections = { { class = "street", name = "Church Street", limit = 25 } },
	},
	{
		id = "school_st",
		from = "r412",
		to = "church_st",
		points = { { 80, 320 }, { 540, 320 } },
		sections = { { class = "street", name = "School Street", limit = 25 } },
	},
	{
		id = "canal_st",
		from = "cr14",
		to = "r412",
		points = { { -165, 60 }, { -165, 500, 210 }, { 80, 560 } },
		sections = { { class = "street", name = "Canal Street", limit = 25 } },
	},
	{
		id = "sugarbush",
		from = "r412",
		to = "cr23",
		points = {
			{ -90, -1320 },
			{ 330, -1250, 260 },
			{ 760, -1560, 260 },
			{ 1130, -1420, 260 },
			{ 1520, -1560 },
		},
		sections = { { class = "lane", name = "Sugarbush Lane", limit = 25 } },
	},
	{
		id = "pit",
		from = "cr14",
		to = "r412",
		points = {
			{ -2380, 20 },
			{ -2370, 480, 260 },
			{ -2640, 960, 300 },
			{ -2560, 1750, 400 },
			{ -2130, 2480, 420 },
			{ -1350, 2820, 600 },
			{ -700, 3230, 420 },
			{ -120, 3230 },
		},
		sections = {
			{ class = "lane", name = "Pit Road", limit = 25 },
			{ near = { -2590, 1500 }, class = "lane", name = "Vanner Flats Road", limit = 25 },
		},
		bridges = {
			{
				near = { -700, 3190 },
				length = 150,
				kind = "truss",
				name = "Flats Bridge",
				over = "river",
			},
		},
	},
	{
		id = "camp",
		from = "cr9",
		bulb = true,
		points = { { 2110, 700 }, { 2470, 610, 260 }, { 2900, 470, 300 }, { 3360, 640 } },
		sections = { { class = "lane", name = "Camp Lane", limit = 25 } },
	},
	{
		id = "ramp_sb_off",
		from = "bypass",
		to = "cr14",
		merge = "start",
		points = {
			{ WEST - LANE, -770 },
			{ WEST - LANE, -500, 1000 },
			{ WEST - 165, -150, 420 },
			{ WEST - 165, 12 },
		},
		sections = { { class = "ramp", name = "Exit 2 southbound", limit = 35 } },
	},
	{
		id = "ramp_sb_on",
		from = "cr14",
		to = "bypass",
		merge = "end",
		points = {
			{ WEST - 165, 12 },
			{ WEST - 165, 180, 420 },
			{ WEST - LANE, 540, 1000 },
			{ WEST - LANE, 790 },
		},
		sections = { { class = "ramp", name = "Bypass south entrance", limit = 35 } },
	},
	{
		id = "ramp_nb_off",
		from = "bypass",
		to = "cr14",
		merge = "start",
		points = {
			{ WEST + LANE, 750 },
			{ WEST + LANE, 500, 1000 },
			{ WEST + 165, 180, 420 },
			{ WEST + 165, 12 },
		},
		sections = { { class = "ramp", name = "Exit 2 northbound", limit = 35 } },
	},
	{
		id = "ramp_nb_on",
		from = "cr14",
		to = "bypass",
		merge = "end",
		points = {
			{ WEST + 165, 12 },
			{ WEST + 165, -150, 420 },
			{ WEST + LANE, -500, 1000 },
			{ WEST + LANE, -770 },
		},
		sections = { { class = "ramp", name = "Bypass north entrance", limit = 35 } },
	},
} :: { Entry }

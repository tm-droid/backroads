--!strict
--!native
--!optimize 2
-- The county before anyone built on it: valley, hills, river, lake, brook, and the patchwork of fields and woods.
local Rng = require(script.Parent.Rng)

local Land = {}
Land.HALF = 4000 -- the map runs from -HALF to HALF both ways
Land.LAKE = 196 -- water level of Stillman Lake
Land.DAM = -30 -- z of the mill dam in town

local noise, abs, max, min, exp, sqrt =
	math.noise, math.abs, math.max, math.min, math.exp, math.sqrt

local function smooth(a: number, b: number, x: number): number
	local k = math.clamp((x - a) / (b - a), 0, 1)
	return k * k * (3 - 2 * k)
end
Land.smooth = smooth

-- A smooth line through values spaced evenly in z, looked up from a table.
local function curve(z0: number, gap: number, values: { number }): (number) -> number
	local step, out = 8, {}
	local count = (#values - 1) * gap / step
	for i = 0, count do
		local t = i * step / gap
		local j = min(#values - 1, 1 + t // 1)
		local f = t - (j - 1)
		local b, c = values[j], values[j + 1]
		local a, d = values[j - 1] or (2 * b - c), values[j + 2] or (2 * c - b)
		out[i + 1] = b
			+ 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
	end
	return function(z: number): number
		local t = math.clamp((z - z0) / step, 0, count - 0.001)
		local i = t // 1
		local f = t - i
		return out[i + 1] * (1 - f) + out[i + 2] * f
	end
end

-- Centre line of the Vanner Kill, north to south.
local riverX =
	curve(-4000, 800, { -900, -790, -960, -720, -700, -450, -670, -850, -650, -700, -980 })
Land.riverX = riverX

-- Distance to the middle of the river (about right close to it).
local function riverDist(x: number, z: number): number
	local rx = riverX(z)
	local lean = (riverX(z + 16) - riverX(z - 16)) / 32
	return abs(x - rx) / sqrt(1 + lean * lean)
end
Land.riverDist = riverDist

-- Water level in the river: a gentle fall, and a drop at the mill dam.
function Land.riverLevel(z: number): number
	return if z < Land.DAM then 114.5 - (z + 4000) * 0.0005 else 101 - (z - Land.DAM) * 0.0006
end

-- Stillman Brook runs from the lake down to the river. Points: x, z, height of its bed.
local BROOK = {
	{ 2360, 1950, 194 },
	{ 2060, 2130, 180 },
	{ 1700, 2220, 160 },
	{ 1250, 2260, 142 },
	{ 800, 2230, 128 },
	{ 330, 2290, 117 },
	{ -120, 2350, 109 },
	{ -560, 2480, 98 },
}

local function brook(x: number, z: number): (number, number)
	local best, bed = 1e9, 0
	if z < 1700 or z > 2700 or x < -760 or x > 2500 then
		return best, bed
	end
	local wx, wz = x + 34 * noise(x / 130, z / 130, 6.6), z + 34 * noise(x / 130, z / 130, 2.2)
	for i = 2, #BROOK do
		local a, b = BROOK[i - 1], BROOK[i]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local t = math.clamp(((wx - a[1]) * dx + (wz - a[2]) * dz) / (dx * dx + dz * dz), 0, 1)
		local d = sqrt((wx - a[1] - dx * t) ^ 2 + (wz - a[2] - dz * t) ^ 2)
		if d < best then
			best, bed = d, a[3] + (b[3] - a[3]) * t
		end
	end
	return best, bed
end
Land.brook = brook

-- Distance outside the lake shore; negative in the lake.
local function lakeDist(x: number, z: number): number
	local dx, dz = (x - 2960) / 630, (z - 1500) / 860
	local r = sqrt(dx * dx + dz * dz)
	local bay = 0.42 * noise(x / 480, z / 480, 4.4) + 0.12 * noise(x / 150, z / 150, 9.2)
	-- A wooded point runs out from the north shore
	local spit = 0.5 * exp(-((x - 3080) / 110) ^ 2) * smooth(1330, 1000, z)
	return (r - 1 + bay + spit) * 700
end
Land.lakeDist = lakeDist

-- The lie of the land without the river's own channel. Roads are laid out on this.
local function ground(x: number, z: number): number
	local w = riverDist(x, z)
	local level = 112 - (z + 4000) * 0.0011 - 11 * smooth(-420, 420, z)
	local east = 0.8 * smooth(250, 1750, x) + 0.2 * smooth(-100, 700, x)
	local west = smooth(-2150, -3500, x)
	local flat = smooth(150, 1100, w)
	local h = level + 13 + 15 * smooth(40, 900, w) + 92 * east + 78 * west
	-- Tabor Ridge, with a low saddle where the road goes over. In the north it swings east, leaving a high hollow.
	local crest = 1760 + 120 * noise(z / 1100, 3.1, 0) + 850 * smooth(-500, -1500, z)
	local gap = 1 - 0.8 * exp(-((z - 60) / 430) ^ 2) - 0.78 * smooth(1750, 2150, z)
	h += (84 + 40 * noise(z / 620, 7.7, 0)) * gap * exp(-((x - crest) / 390) ^ 2)
	-- Long hills left by the ice, running north and south
	h += (17 + 25 * max(east, west)) * noise(x / 300, z / 640, 1.3) * flat
	h += (5 + 8 * max(east, west)) * noise(x / 135, z / 190, 5.5) * flat
	h += 1.1 * noise(x / 34, z / 34, 8.8)
	-- Wooded hills all round the edge, open where the valley runs out
	local edge = ((x / 4000) ^ 6 + (z / 4000) ^ 6) ^ (1 / 6) * 4000
		+ 160 * noise(x / 700, z / 700, 6.1)
	local mouth = if abs(z) > abs(x) then smooth(250, 900, abs(x + 420)) else 1
	h += (150 + 70 * noise(x / 520, z / 520, 2.9)) * smooth(3300, 4100, edge) * (0.12 + 0.88 * mouth)
	local d = lakeDist(x, z)
	if d < 640 then
		local shore = Land.LAKE + 1.2 + (if d > 0 then d * 0.052 else max(-26, d * 0.11))
		h = shore + (h - shore) * smooth(60, 640, d)
	end
	return h
end
Land.ground = ground

-- The land with the river and brook cut into it.
function Land.natural(x: number, z: number): number
	local h = ground(x, z)
	local w = riverDist(x, z)
	if w < 190 then
		local level = Land.riverLevel(z)
		local half = 44 + 9 * noise(x / 90, z / 90, 3.7)
		local bank = level - 7 + max(0, w - half + 10) * 0.62
		if z > Land.DAM - 4 and z < Land.DAM + 60 then
			bank += 0.4 * noise(x / 9, z / 9, 1) -- broken rock below the dam
		end
		h = min(h, bank)
	end
	local b, bed = brook(x, z)
	if b < 70 then
		h = min(h, bed + max(0, b - 6) * 0.55 + 0.5 * noise(x / 11, z / 11, 4))
	end
	return h
end

-- Water level here, or nil where there can be none.
function Land.water(x: number, z: number): number?
	if riverDist(x, z) < 130 then
		return Land.riverLevel(z)
	elseif lakeDist(x, z) < 60 then
		return Land.LAKE
	end
	return nil
end

-- Fields: a leaning grid of uneven four-sided lots, as farmland here is divided.
local LOT_W, LOT_D, TURN = 470, 350, math.rad(8)
local COS, SIN = math.cos(TURN), math.sin(TURN)
export type Lot = { i: number, j: number, use: string }

local function corner(i: number, j: number): (number, number)
	local u = (i + 0.36 * (Rng.hash(i, j, 21) - 0.5)) * LOT_W
	local v = (j + 0.42 * (Rng.hash(i, j, 22) - 0.5)) * LOT_D
	return u * COS - v * SIN, u * SIN + v * COS
end
Land.corner = corner

local function side(x: number, z: number, i: number, j: number, i2: number, j2: number): number
	local ax, az = corner(i, j)
	local bx, bz = corner(i2, j2)
	return (bx - ax) * (z - az) - (bz - az) * (x - ax)
end

local uses: { [number]: string } = {}
function Land.use(i: number, j: number): string
	local key = i * 4096 + j
	local known = uses[key]
	if known then
		return known
	end
	local ax, az = corner(i, j)
	local bx, bz = corner(i + 1, j + 1)
	local x, z = (ax + bx) / 2, (az + bz) / 2
	local steep = max(
		abs(ground(x + 90, z) - ground(x - 90, z)),
		abs(ground(x, z + 90) - ground(x, z - 90))
	) / 180
	local pick = Rng.hash(i, j, 23)
	-- Woods gather together, as they do on the poorer land
	local wild = noise(x / 900, z / 1100, 3.7) + 0.35 * (pick - 0.5)
	local use = "hay"
	if x > -330 and x < 900 and z > -640 and z < 900 then
		use = "village"
	elseif
		max(abs(x), abs(z)) > 3500
		or steep > 0.15 + 0.08 * pick
		or wild > 0.09 and riverDist(x, z) >= 520
	then
		use = "woods"
	elseif riverDist(x, z) < 520 then
		use = if pick < 0.45 then "corn" elseif pick < 0.85 then "hay" else "woods" -- flat, rich river land
	elseif pick < 0.24 then
		use = "corn"
	elseif pick < 0.55 then
		use = "pasture"
	elseif wild > 0.03 then
		use = "brush" -- a field going back to trees
	end
	uses[key] = use
	return use
end

-- The lot a point is in.
function Land.lot(x: number, z: number): (number, number)
	local i = (x * COS + z * SIN) / LOT_W // 1
	local j = (z * COS - x * SIN) / LOT_D // 1
	for _ = 1, 3 do
		if side(x, z, i, j, i + 1, j) < 0 then
			j -= 1
		elseif side(x, z, i + 1, j + 1, i, j + 1) < 0 then
			j += 1
		elseif side(x, z, i, j + 1, i, j) < 0 then
			i -= 1
		elseif side(x, z, i + 1, j, i + 1, j + 1) < 0 then
			i += 1
		else
			break
		end
	end
	return i, j
end

function Land.useAt(x: number, z: number): string
	local i, j = Land.lot(x, z)
	return Land.use(i, j)
end

-- By October about half the corn has been cut for feed
function Land.cut(x: number, z: number): boolean
	local i, j = Land.lot(x, z)
	return Rng.hash(i, j, 24) < 0.45
end

return Land

--!strict
-- How uneven each surface is: a height in metres for every spot, always the same there. The road itself is made of smooth
-- slabs; this is what the springs, the head and the hands feel of patches, washboard and clods.
local Rough = {}

-- Each layer: how far apart the waves lie in metres, and how high
local LAYERS: { [string]: { { number } } } = {
	Tarmac = { { 6.5, 0.020 }, { 1.9, 0.0060 } },
	Concrete = { { 5, 0.012 }, { 1.6, 0.0050 } },
	Gravel = { { 3.1, 0.044 }, { 0.8, 0.0150 } },
	Dirt = { { 3.4, 0.062 }, { 1.1, 0.0200 } },
	Grass = { { 3.7, 0.150 }, { 1.3, 0.0560 } },
}
LAYERS.Ice = LAYERS.Tarmac
-- Old patches and frost heaves in tarmac: few, short and sharper
local PATCH, PATCHES = 2.7, 0.030

-- How far into a patch or heave a spot lies, 0 on plain road
function Rough.patch(x: number, z: number): number
	return math.max(0, math.noise(x / PATCH, z / PATCH, 41.7) - 0.42)
end

function Rough.height(surface: string, x: number, z: number): number
	local h = 0
	for i, layer in LAYERS[surface] or LAYERS.Tarmac do
		h += math.noise(x / layer[1], z / layer[1], i * 7.31) * layer[2]
	end
	if surface == "Tarmac" then
		h += Rough.patch(x, z) * PATCHES
	end
	return h
end

-- Height under a wheel, and how fast it rises as the wheel rolls on at vx, vz (m/s)
function Rough.under(
	surface: string,
	x: number,
	z: number,
	vx: number,
	vz: number
): (number, number)
	local h = Rough.height(surface, x, z)
	local fast = math.sqrt(vx * vx + vz * vz)
	if fast < 0.05 then
		return h, 0
	end
	-- A tyre rolls over what is shorter than its own footprint, so look that far ahead
	local t = 0.12 / math.max(fast, 1)
	return h, (Rough.height(surface, x + vx * t, z + vz * t) - h) / t
end

return Rough

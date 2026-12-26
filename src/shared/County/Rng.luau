--!strict
-- Random numbers that come out the same in Studio, in the game and in the tests.
local Rng = {}
Rng.__index = Rng

export type Rng = typeof(setmetatable({} :: { state: number }, Rng))

-- One number from 0 to 1 for a pair of whole numbers and a seed.
function Rng.hash(a: number, b: number, seed: number): number
	local h = bit32.bxor(
		(a * 73856093) % 4294967296,
		(b * 19349663) % 4294967296,
		(seed * 83492791) % 4294967296
	)
	h = bit32.bxor(h, bit32.rshift(h, 15))
	h = (h % 65536 * 60493 + bit32.rshift(h, 16) * 13) % 4294967296
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = (h % 65536 * 40503 + bit32.rshift(h, 16) * 7919) % 4294967296
	return bit32.bxor(h, bit32.rshift(h, 16)) / 4294967296
end

local function times(h: number, k: number): number
	return (bit32.band(bit32.rshift(h, 16) * k, 0xFFFF) * 65536 + bit32.band(h, 0xFFFF) * k)
		% 4294967296
end
-- As above, but spread evenly: hash never gets past 0.72. The county is built with hash, so only things chosen while
-- playing (colours, which car stands where) may use this one.
function Rng.even(a: number, b: number, seed: number): number
	local h = seed * 7919 + 13
	for _, v in { a, b } do
		h = times(bit32.bxor(h, v % 4294967296), 0x9E3779B1)
		h = times(bit32.bxor(h, bit32.rshift(h, 15)), 0x85EBCA77)
		h = bit32.bxor(h, bit32.rshift(h, 13))
	end
	return bit32.bxor(h, bit32.rshift(h, 16)) / 4294967296
end

function Rng.new(seed: number): Rng
	return setmetatable({ state = (seed * 7919 + 13) % 2147483647 + 1 }, Rng)
end

-- A number between lo and hi, or 0 to 1.
function Rng.next(self: Rng, lo: number?, hi: number?): number
	self.state = (self.state * 48271) % 2147483647
	local a, b = lo or 0, hi or 1
	return a + (b - a) * (self.state / 2147483647)
end

function Rng.pick<T>(self: Rng, list: { T }): T
	return list[math.min(#list, 1 + math.floor(Rng.next(self) * #list))]
end

return Rng

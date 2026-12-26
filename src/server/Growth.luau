--!strict
-- Tells each player where every plant in the county stands, as one small block of bytes. Nothing grows on the
-- server: src/client/Plants.luau puts up what is near each player.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local County = require(ReplicatedStorage.Shared.County)

local Growth = {}
Growth.KINDS =
	{ "sugar_maple", "oak", "hemlock", "pine", "red_cedar", "bush", "hedge", "sumac", "goldenrod" }
local ROW = 9 -- bytes: kind, x, z, y, height, turn

function Growth.start()
	local number: { [string]: number } = {}
	for i, name in Growth.KINDS do
		number[name] = i
	end
	local data, scenery = County.load(), County.scenery()
	local all = {}
	for _, list in { scenery.trees, scenery.bushes } do
		for _, t in list do
			if number[t.kind] then
				table.insert(all, t)
			end
		end
	end
	local block = buffer.create(#all * ROW)
	for i, t in all do
		local at = (i - 1) * ROW
		buffer.writeu8(block, at, number[t.kind])
		buffer.writei16(block, at + 1, math.round(t.x * 4))
		buffer.writei16(block, at + 3, math.round(t.z * 4))
		buffer.writeu16(block, at + 5, math.round(math.clamp(data.height(t.x, t.z), 0, 1300) * 50))
		buffer.writeu8(block, at + 7, math.clamp(math.round(t.tall * 2), 1, 255))
		buffer.writeu8(block, at + 8, math.round(t.turn / (2 * math.pi) % 1 * 255))
	end
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Growth"
	ask.OnServerInvoke = function()
		return block, Growth.KINDS
	end
	ask.Parent = ReplicatedStorage
end

return Growth

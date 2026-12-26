--!strict
-- A soft round glow, drawn once and shared: the low sun, and headlamps coming towards you.
local AssetService = game:GetService("AssetService")
local Glow = {}
local SIDE = 96
local kept: Content? = nil

function Glow.picture(): Content
	if kept then
		return kept
	end
	-- Not every place may make pictures, and memory can run out: then there is no glow, and nothing else breaks
	local ok, image = pcall(function()
		return AssetService:CreateEditableImage({ Size = Vector2.new(SIDE, SIDE) })
	end)
	if not ok or not image then
		kept = Content.none
		return Content.none
	end
	local bytes = buffer.create(SIDE * SIDE * 4)
	for y = 0, SIDE - 1 do
		for x = 0, SIDE - 1 do
			local r = math.sqrt((x + 0.5 - SIDE / 2) ^ 2 + (y + 0.5 - SIDE / 2) ^ 2) / (SIDE / 2)
			local a = math.max(0, 1 - r) ^ 2 * 0.55 + math.max(0, 1 - r * 5) ^ 1.5 * 0.45
			buffer.writeu32(
				bytes,
				(y * SIDE + x) * 4,
				bit32.bor(0x00FFFFFF, bit32.lshift(math.floor(a * 255), 24))
			)
		end
	end
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(SIDE, SIDE), bytes)
	kept = Content.fromObject(image)
	return kept :: Content
end

-- One plain value, as the smaller pictures of a surface want it: red in the lowest byte, solid in the highest
local plains: { [number]: Content } = {}
function Glow.plain(value: number): Content
	if not plains[value] then
		local image = AssetService:CreateEditableImage({ Size = Vector2.new(8, 8) })
		local b = buffer.create(256)
		for i = 0, 63 do
			buffer.writeu32(b, i * 4, value)
		end
		image:WritePixelsBuffer(Vector2.zero, Vector2.new(8, 8), b)
		plains[value] = Content.fromObject(image)
	end
	return plains[value]
end

return Glow

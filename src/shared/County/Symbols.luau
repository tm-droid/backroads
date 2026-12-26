--!strict
-- The black pictures on yellow warning signs, as American roads have them, made of bars and dots.
-- Positions run from 0 to 1 across the upright square inside the diamond, y downwards.
local Symbols = {}
export type Shape = {
	round: boolean, -- an oval, else a bar with square ends
	x: number, -- middle
	y: number,
	w: number,
	h: number,
	turn: number, -- degrees, clockwise
	colour: Color3?,
}

local RED, WHITE = Color3.fromRGB(186, 28, 30), Color3.fromRGB(246, 246, 246)

local function pen(list: { Shape }, flip: boolean?)
	local function put(round: boolean, x, y, w, h, turn, colour)
		table.insert(list, {
			round = round,
			x = if flip then 1 - x else x,
			y = y,
			w = w,
			h = h,
			turn = if flip then -turn else turn,
			colour = colour,
		})
	end
	local self = {}
	function self.dot(x: number, y: number, w: number, h: number?, turn: number?, colour: Color3?)
		put(true, x, y, w, h or w, turn or 0, colour)
	end
	function self.box(x: number, y: number, w: number, h: number, turn: number?, colour: Color3?)
		put(false, x, y, w, h, turn or 0, colour)
	end
	-- A stroke through points, rounded where it bends
	function self.line(wide: number, points: { { number } })
		for i = 1, #points - 1 do
			local a, b = points[i], points[i + 1]
			local dx, dy = b[1] - a[1], b[2] - a[2]
			local long = math.sqrt(dx * dx + dy * dy)
			local turn = math.deg(math.atan2(dy, dx))
			put(false, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, long, wide, turn, nil)
			if i > 1 then
				put(true, a[1], a[2], wide, wide, 0, nil)
			end
		end
	end
	-- An arrow's head with its point at x, y, looking the way of turn (0 is right, -90 up)
	function self.head(x: number, y: number, long: number, wide: number, turn: number)
		local c, s = math.cos(math.rad(turn)), math.sin(math.rad(turn))
		local steps = 18
		for i = 1, steps do
			local back = (i - 0.5) / steps
			put(
				false,
				x - c * back * long,
				y - s * back * long,
				long / steps * 1.25,
				wide * back,
				turn,
				nil
			)
		end
	end
	return self
end

-- The shapes for a sign's text, or nil when it says it in words
function Symbols.shapes(text: string): { Shape }?
	local list: { Shape } = {}
	local side = string.match(text, " (%a+)$")
	local p = pen(list, side == "left")
	if string.sub(text, 1, 5) == "curve" then
		p.line(
			0.13,
			{ { 0.33, 1 }, { 0.33, 0.66 }, { 0.36, 0.52 }, { 0.43, 0.40 }, { 0.60, 0.25 } }
		)
		p.head(0.82, 0.06, 0.34, 0.36, -41)
	elseif string.sub(text, 1, 9) == "side road" then
		p.line(0.15, { { 0.38, -0.02 }, { 0.38, 1.02 } })
		p.line(0.15, { { 0.38, 0.5 }, { 0.94, 0.5 } })
	elseif text == "stop ahead" then
		p.line(0.10, { { 0.5, 0.40 }, { 0.5, 0.14 } })
		p.head(0.5, -0.08, 0.26, 0.30, -90)
		for i, colour in { WHITE, RED } do
			local size = if i == 1 then 0.56 else 0.49
			for k = 0, 3 do
				p.box(0.5, 0.74, size, size * 0.414, k * 45, colour)
			end
		end
	elseif text == "signal ahead" then
		p.box(0.5, 0.5, 0.36, 1.02)
		p.dot(0.5, 0.19, 0.24, nil, nil, RED)
		p.dot(0.5, 0.50, 0.24, nil, nil, Color3.fromRGB(246, 196, 40))
		p.dot(0.5, 0.81, 0.24, nil, nil, Color3.fromRGB(28, 138, 78))
	elseif text == "deer" then
		-- Leaping to the left
		p.dot(0.55, 0.50, 0.46, 0.21, 16)
		p.dot(0.38, 0.44, 0.24, 0.23, 20)
		p.dot(0.71, 0.55, 0.24, 0.22, 10)
		p.line(0.12, { { 0.34, 0.42 }, { 0.25, 0.27 } })
		p.line(0.09, { { 0.29, 0.38 }, { 0.215, 0.25 } })
		p.dot(0.185, 0.245, 0.19, 0.095, -24)
		p.line(0.035, { { 0.26, 0.22 }, { 0.33, 0.17 } })
		p.line(0.028, { { 0.225, 0.20 }, { 0.255, 0.09 }, { 0.22, -0.01 } })
		p.line(0.028, { { 0.25, 0.12 }, { 0.33, 0.05 }, { 0.33, -0.03 } })
		p.line(0.026, { { 0.255, 0.09 }, { 0.175, 0.05 } })
		p.line(0.058, { { 0.33, 0.50 }, { 0.19, 0.58 }, { 0.215, 0.70 } })
		p.line(0.058, { { 0.38, 0.54 }, { 0.28, 0.66 }, { 0.325, 0.77 } })
		p.line(0.085, { { 0.75, 0.58 }, { 0.80, 0.70 } })
		p.line(0.052, { { 0.80, 0.69 }, { 0.75, 0.80 }, { 0.86, 0.94 } })
		p.line(0.052, { { 0.78, 0.62 }, { 0.87, 0.72 }, { 0.84, 0.82 }, { 0.96, 0.92 } })
		p.dot(0.83, 0.485, 0.10, 0.05, -35)
	elseif text == "tractor" then
		-- Heading left, its driver up behind
		local yellow = Color3.fromRGB(246, 190, 28)
		p.box(0.31, 0.49, 0.40, 0.20)
		p.line(0.035, { { 0.22, 0.42 }, { 0.22, 0.20 } })
		p.box(0.55, 0.58, 0.22, 0.10)
		p.dot(0.70, 0.66, 0.56)
		p.dot(0.70, 0.66, 0.40, nil, nil, yellow)
		p.dot(0.70, 0.66, 0.30)
		p.dot(0.19, 0.78, 0.32)
		p.dot(0.19, 0.78, 0.19, nil, nil, yellow)
		p.dot(0.19, 0.78, 0.11)
		p.line(0.13, { { 0.69, 0.40 }, { 0.665, 0.18 } })
		p.dot(0.65, 0.05, 0.14)
		p.line(0.05, { { 0.66, 0.17 }, { 0.54, 0.29 }, { 0.47, 0.26 } })
		p.line(0.04, { { 0.50, 0.40 }, { 0.46, 0.25 } })
	elseif text == "school" then
		-- Two children walking to the left, the bigger one behind
		for i, k in { { x = 0.68, top = 0.04, tall = 0.94 }, { x = 0.27, top = 0.20, tall = 0.78 } } do
			local function at(x: number, y: number): { number }
				return { k.x + x * k.tall, k.top + y * k.tall }
			end
			local t = k.tall
			p.dot(k.x - 0.01, k.top + 0.075 * t, 0.15 * t)
			p.line(0.17 * t, { at(0, 0.24), at(0.01, 0.50) })
			p.dot(k.x, k.top + 0.22 * t, 0.17 * t, 0.13 * t)
			p.line(0.055 * t, { at(-0.05, 0.22), at(-0.14, 0.36), at(-0.21, 0.33) })
			p.line(0.055 * t, { at(0.05, 0.22), at(0.13, 0.36), at(0.10, 0.46) })
			p.line(0.075 * t, { at(-0.03, 0.50), at(-0.09, 0.74), at(-0.12, 0.95) })
			p.line(0.075 * t, { at(0.05, 0.50), at(0.11, 0.72), at(0.21, 0.90) })
			p.line(0.05 * t, { at(-0.12, 0.95), at(-0.19, 0.95) })
			p.line(0.05 * t, { at(0.21, 0.90), at(0.17, 0.96) })
			if i == 2 then
				p.box(k.x + 0.125 * t, k.top + 0.50 * t, 0.13 * t, 0.10 * t)
			end
		end
	else
		return nil
	end
	return list
end

local OVER = 1.42 -- the diamond is this much wider than the square it was cut from
Symbols.OVER = OVER
local BLACK = Color3.fromRGB(20, 20, 20)

local function frame(parent: Instance, x: number, y: number, w: number, h: number): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint, f.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(x, y)
	f.Size, f.BorderSizePixel = UDim2.fromScale(w, h), 0
	f.Parent = parent
	return f
end
-- A thin line just inside the edge, with rounded corners
local function border(parent: Instance, w: number, h: number, colour: Color3, wide: number): Frame
	local f = frame(parent, 0.5, 0.5, w, h)
	f.BackgroundTransparency = 1
	local corner, stroke = Instance.new("UICorner"), Instance.new("UIStroke")
	corner.CornerRadius, corner.Parent = UDim.new(0.06, 0), f
	stroke.Thickness, stroke.Color, stroke.Parent = wide, colour, f
	return f
end
local function words(
	parent: Instance,
	text: string,
	colour: Color3,
	x: number,
	y: number,
	w: number,
	h: number
): TextLabel
	local label = Instance.new("TextLabel")
	label.AnchorPoint, label.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(x, y)
	label.Size, label.BackgroundTransparency = UDim2.fromScale(w, h), 1
	label.TextColor3, label.TextScaled, label.Font = colour, true, Enum.Font.GothamBold
	label.Text, label.ZIndex = text, 5
	label.Parent = parent
	return label
end
local function paint(parent: Instance, shapes: { Shape }, ink: Color3)
	for i, s in shapes do
		local f = frame(parent, s.x, s.y, s.w, s.h)
		f.Rotation, f.BackgroundColor3, f.ZIndex = s.turn, s.colour or ink, i + 3
		if s.round then
			local full = Instance.new("UICorner")
			full.CornerRadius, full.Parent = UDim.new(1, 0), f
		end
	end
end

-- Other signs that are more than plain words on a plate
local FACES: { [string]: (gui: SurfaceGui, text: string, ink: Color3) -> () } = {
	speed = function(gui, text, ink)
		border(gui, 0.92, 0.935, ink, 3)
		words(gui, "SPEED", ink, 0.5, 0.17, 0.80, 0.19)
		words(gui, "LIMIT", ink, 0.5, 0.36, 0.72, 0.19)
		words(gui, text, ink, 0.5, 0.70, 0.86, 0.52)
	end,
	-- The way on a small plate, and under it the state's white shield or the county's blue five-sided one
	route = function(gui, text, ink)
		local way, number = string.match(text, "^(%a+) (%d+)$")
		local county = way == "COUNTY"
		local back = frame(gui, 0.5, 0.5, 1, 1)
		back.BackgroundColor3 = if county then Color3.fromRGB(244, 244, 240) else BLACK
		if county then
			local blue, gold = Color3.fromRGB(22, 62, 128), Color3.fromRGB(250, 206, 60)
			local list: { Shape } = {}
			local p = pen(list)
			p.box(0.5, 0.40, 0.84, 0.64, 0, blue)
			for i = 0, 8 do
				p.box(0.5, 0.735 + i * 0.025, 0.84 * (1 - (i + 0.5) / 9), 0.034, 0, blue)
			end
			paint(gui, list, blue)
			for _, l in
				{
					words(gui, "COUNTY", gold, 0.5, 0.18, 0.72, 0.15),
					words(gui, number or "", gold, 0.5, 0.50, 0.72, 0.48),
				}
			do
				l.ZIndex = 30
			end
		else
			local plate = frame(gui, 0.5, 0.13, 1, 0.26)
			plate.BackgroundColor3 = Color3.fromRGB(244, 244, 240)
			words(gui, way or "", ink, 0.5, 0.135, 0.86, 0.21)
			local list: { Shape } = {}
			local p = pen(list)
			local white = Color3.fromRGB(244, 244, 240)
			p.box(0.5, 0.52, 0.84, 0.34, 0, white)
			p.dot(0.5, 0.66, 0.84, 0.58, 0, white)
			p.dot(0.29, 0.345, 0.42, 0.10, 0, white)
			p.dot(0.71, 0.345, 0.42, 0.10, 0, white)
			paint(gui, list, white)
			words(gui, number or "", ink, 0.5, 0.60, 0.74, 0.44).ZIndex = 30
		end
	end,
	oneway = function(gui, text, ink)
		local list: { Shape } = {}
		local p = pen(list)
		p.box(0.40, 0.5, 0.66, 0.50)
		for i = 0, 11 do
			p.box(0.72 + (i + 0.5) * 0.02, 0.5, 0.023, 0.86 * (1 - (i + 0.5) / 12))
		end
		paint(gui, list, ink)
		words(gui, text, BLACK, 0.42, 0.5, 0.58, 0.40).ZIndex = 30
	end,
	-- Bends: a fat arrow point that fills the plate
	chevron = function(gui, text, ink)
		local list: { Shape } = {}
		local p = pen(list, text == "<")
		for i = 0, 15 do
			local t = (i + 0.5) / 16
			for side = -1, 1, 2 do
				p.box(0.33 + 0.42 * (1 - t), 0.5 + side * t * 0.43, 0.34, 0.034)
			end
		end
		paint(gui, list, ink)
	end,
	-- The ends of a bridge: slanting stripes
	marker = function(gui, _, ink)
		-- Five black and five yellow, running down towards the side you pass on
		local steps: { ColorSequenceKeypoint } = {}
		for i = 0, 9 do
			local colour = if i % 2 == 0 then ink else Color3.fromRGB(246, 190, 28)
			table.insert(
				steps,
				ColorSequenceKeypoint.new(i / 10 + (if i == 0 then 0 else 0.002), colour)
			)
			table.insert(steps, ColorSequenceKeypoint.new((i + 1) / 10, colour))
		end
		-- Square, so that they run at 45 degrees; the plate shows its middle
		local f, ramp = frame(gui, 0.5, 0.5, 3.5, 1), Instance.new("UIGradient")
		f.BackgroundColor3 = Color3.new(1, 1, 1)
		ramp.Color, ramp.Rotation, ramp.Parent = ColorSequence.new(steps), 45, f
	end,
	-- Five sides: a square turned on its corner for the roof, half a square under it
	school = function(gui, _, ink)
		local green = Color3.fromRGB(196, 222, 44)
		for i, by in { 0.93, 0.87 } do
			local colour = if i == 1 then ink else green
			for _, turn in { 45, 0 } do
				local side = by * (if turn == 45 then 0.7071 else 1)
				local f = frame(
					gui,
					0.5,
					if turn == 45 then 0.5 else 0.5 + by / 4,
					side,
					if turn == 45 then side else by / 2
				)
				f.Rotation, f.BackgroundColor3, f.ZIndex = turn, colour, i
			end
		end
		local inner = frame(gui, 0.5, 0.56, 0.60, 0.60)
		inner.BackgroundTransparency, inner.ZIndex = 1, 3
		paint(inner, Symbols.shapes("school") or {}, ink)
	end,
	donotenter = function(gui, text, ink)
		if text ~= "DO NOT ENTER" then
			border(gui, 0.93, 0.93, ink, 3)
			words(gui, string.gsub(text, " ", "\n"), ink, 0.5, 0.5, 0.84, 0.72)
			return
		end
		local back = frame(gui, 0.5, 0.5, 1, 1)
		back.BackgroundColor3 = ink
		paint(gui, {
			{ round = true, x = 0.5, y = 0.5, w = 0.96, h = 0.96, turn = 0, colour = RED },
			{ round = false, x = 0.5, y = 0.5, w = 0.74, h = 0.15, turn = 0, colour = ink },
		}, ink)
		words(gui, "DO NOT", ink, 0.5, 0.27, 0.56, 0.17)
		words(gui, "ENTER", ink, 0.5, 0.73, 0.56, 0.17)
	end,
}

-- Draws the face of a sign; false when plain words will do
function Symbols.draw(gui: SurfaceGui, kind: string, text: string, ink: Color3): boolean
	if FACES[kind] then
		FACES[kind](gui, text, ink)
		return true
	elseif kind ~= "warning" then
		return false
	end
	border(gui, 0.91 / OVER, 0.91 / OVER, ink, 3).Rotation = 45
	local shapes = Symbols.shapes(text)
	if shapes then
		local inner = frame(gui, 0.5, 0.5, 0.70 / OVER, 0.70 / OVER)
		inner.BackgroundTransparency = 1
		paint(inner, shapes, ink)
	else
		words(gui, string.upper(text), ink, 0.5, 0.5, 0.82 / OVER, 0.78 / OVER)
	end
	return true
end

return Symbols

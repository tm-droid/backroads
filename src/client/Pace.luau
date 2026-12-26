--!strict
-- Keeps a slow phone driveable: when frames come too slowly for a while, scenery that is noticed least goes first.
local UserInputService = game:GetService("UserInputService")
local Arrive = require(script.Parent.Arrive)
local Mirrors = require(script.Parent.Mirrors)
local People = require(script.Parent.People)
local Plants = require(script.Parent.Plants)

local Pace = {}
type Level = { near: number, far: number, sway: number, people: number, mirrors: number }
local LEVELS: { Level } = {
	{ near = 300, far = 1500, sway = 130, people = 420, mirrors = 1 },
	{ near = 230, far = 1100, sway = 0, people = 320, mirrors = 1 },
	{ near = 170, far = 800, sway = 0, people = 220, mirrors = 2 },
	{ near = 120, far = 520, sway = 0, people = 140, mirrors = 4 },
}
local SLOW, QUICK = 28, 52 -- frames a second
local WINDOW = 4 -- seconds
Pace.level, Pace.rate = 1, 60
local frames, spent, bad, good, settled, raised = 0, 0, 0, 0, 0, false
local focused = true

local function set(level: number)
	Pace.level = level
	local l = LEVELS[level]
	Plants.near, Plants.far, Plants.sway = l.near, l.far, l.sway
	People.seen, Mirrors.every = l.people, l.mirrors
end

function Pace.start()
	UserInputService.WindowFocusReleased:Connect(function()
		focused = false
	end)
	UserInputService.WindowFocused:Connect(function()
		focused, frames, spent = true, 0, 0
	end)
end

function Pace.step(dt: number)
	-- Loading in is slow for everyone
	settled = if Arrive.done then settled + dt else 0
	if settled < 20 or not focused then
		return
	end
	frames += 1
	spent += dt
	if spent < WINDOW then
		return
	end
	Pace.rate = frames / spent
	frames, spent = 0, 0
	bad = if Pace.rate < SLOW then bad + 1 else 0
	good = if Pace.rate > QUICK then good + 1 else 0
	if bad >= 2 and Pace.level < #LEVELS then
		bad = 0
		set(Pace.level + 1)
	elseif good >= 15 and Pace.level > 1 and not raised then
		-- One try at putting some back; if it turns slow again it stays off
		good, raised = 0, true
		set(Pace.level - 1)
	end
end

return Pace

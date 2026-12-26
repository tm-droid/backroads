--!strict
-- What the traffic lights show, worked out from the clock so that everyone sees the same.
local Signals = {}
local MAJOR, YELLOW, CLEAR, MINOR = 24, 4, 1.6, 12
Signals.CYCLE = MAJOR + MINOR + 2 * (YELLOW + CLEAR)

-- `major`: for the through road, or for the road that ends here
function Signals.state(now: number, major: boolean): "Green" | "Yellow" | "Red"
	local t = now % Signals.CYCLE
	if not major then
		t = (t - (MAJOR + YELLOW + CLEAR)) % Signals.CYCLE
	end
	local green = if major then MAJOR else MINOR
	return if t < green then "Green" elseif t < green + YELLOW then "Yellow" else "Red"
end

return Signals

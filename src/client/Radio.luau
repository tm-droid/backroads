--!strict
-- The car radio: three music stations and a county one that talks about the real time and weather.
-- Stations simply play, in step for everyone; there is no picking songs, which Roblox's licence forbids.
local SoundService = game:GetService("SoundService")

local Radio = {}
type Track = { id: number, long: number }
Radio.NAMES = { "Hilltop Country", "The Quarry, classic rock", "Night Owl", "Corbin County Radio" }
local MUSIC: { { Track } } = {
	{
		{ id = 1840347412, long = 191 },
		{ id = 1840347096, long = 185 },
		{ id = 1840347880, long = 241 },
		{ id = 1840347231, long = 222 },
		{ id = 1840347284, long = 140 },
		{ id = 1840347405, long = 161 },
	},
	{
		{ id = 1842945769, long = 184 },
		{ id = 1836381174, long = 200 },
		{ id = 1836381162, long = 269 },
		{ id = 1845334122, long = 255 },
		{ id = 1845223847, long = 257 },
	},
	{
		{ id = 1837430329, long = 190 },
		{ id = 1837430451, long = 160 },
		{ id = 1837411006, long = 101 },
		{ id = 1837410919, long = 151 },
		{ id = 1837410887, long = 244 },
	},
}
local LEVEL = { 0.42, 0.21, 0.32 } -- the rock tracks are mastered twice as loud
local BED: Track = { id = 1835883777, long = 124 }

local out: AudioFader
local music: AudioPlayer
local voice: AudioTextToSpeech
local playing = 0 -- station
local current = 0 -- asset
local nextTalk = 0
local line = 0

local function wire(from: Instance, to: Instance)
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = from, to
	w.Parent = to
end

function Radio.start(bus: AudioFader)
	-- A dashboard speaker: no deep bass, no sparkle, a little strain
	out = Instance.new("AudioFader")
	out.Volume = 0
	local band = Instance.new("AudioEqualizer")
	band.LowGain, band.MidGain, band.HighGain = -16, 1, -13
	band.MidRange = NumberRange.new(320, 4200)
	local strain = Instance.new("AudioDistortion")
	strain.Level = 0.10
	music, voice = Instance.new("AudioPlayer"), Instance.new("AudioTextToSpeech")
	voice.VoiceId, voice.Volume = "11", 0.9
	for _, o in { out, band, strain, music, voice } :: { Instance } do
		o.Parent = SoundService
	end
	wire(music, band)
	wire(voice, band)
	wire(band, strain)
	wire(strain, out)
	wire(out, bus)
end

local function clockWords(hour: number): string
	local h, m = math.floor(hour) % 24, math.floor(hour % 1 * 60 / 5) * 5
	local part = if h < 12
		then "in the morning"
		elseif h < 17 then "in the afternoon"
		elseif h < 21 then "in the evening"
		else "at night"
	local name = if h % 12 == 0 then 12 else h % 12
	return if m == 0
		then `{name} o'clock {part}`
		elseif m < 10 then `{name} oh {m} {part}`
		else `{name} {m} {part}`
end

local function read(name: string): number
	return workspace:GetAttribute(name) or 0
end

local function talk(): string
	local sky = if read("Snowing") > 0.3
		then "Snow is coming down across the county. The plows are out. Leave yourself plenty of room."
		elseif
			read("Rain") > 0.6
		then "It's raining hard out there. Slow down, and watch for standing water on Route 9."
		elseif read("Rain") > 0.1 then "A light drizzle over the hills. The roads are slick."
		elseif
			read("Fog") > 0.4
		then "Heavy fog in the valley this hour. Use your low beams, not your high beams."
		elseif
			read("Cloud") > 0.8
		then "Gray skies from Pell Falls to the state line, but it's dry."
		else "Clear skies over Pell Falls."
	local lines = {
		`This is Corbin County Radio. It's {clockWords(read("Clock"))}. {sky}`,
		"The fire hall is holding its pancake breakfast this Sunday. Bring the family, and bring your own syrup if you're particular.",
		"The highway department says watch for deer at dusk. If you see one, there's another right behind it.",
		`Weather for the drive home. {sky}`,
		"For sale: one hay wagon, two good tires. Ask at the feed store.",
		"The mill road bridge is posted at three tons. That means you, gravel trucks.",
		"Lost, a brown and white beagle, answers to Biscuit. Last seen heading for the diner.",
	}
	line = line % #lines + 1
	return lines[line]
end

-- station 0 is off
function Radio.step(station: number, volume: number)
	out.Volume = if station > 0 then volume * volume * 2.2 else 0
	if station == 0 then
		if playing ~= 0 then
			music:Stop()
			voice:Pause()
			playing, current = 0, 0
		end
		return
	end
	local list = MUSIC[station] or { BED }
	local total = 0
	for _, t in list do
		total += t.long
	end
	-- Everyone's clock agrees, so passengers and other cars hear the same bar
	local at = (workspace:GetServerTimeNow() + station * 997) % total
	local track = list[1]
	for _, t in list do
		track = t
		if at < t.long then
			break
		end
		at -= t.long
	end
	if station ~= playing or track.id ~= current then
		playing, current = station, track.id
		voice:Pause()
		music:Stop()
		music.Asset = "rbxassetid://" .. track.id
		music.Volume = LEVEL[station] or 0.05
		nextTalk = os.clock() + 1.5
		task.spawn(function()
			local t = os.clock()
			while not music.IsReady and os.clock() - t < 10 do
				task.wait(0.1)
			end
			if current == track.id then
				music.TimePosition =
					math.min(at + os.clock() - t, math.max(0, music.TimeLength - 1))
				music:Play()
			end
		end)
	end
	if station == 4 and os.clock() > nextTalk and not voice.IsPlaying then
		nextTalk = os.clock() + 22
		task.spawn(function()
			voice.Text = talk()
			local ok = pcall(function()
				voice:LoadAsync()
			end)
			if ok and playing == 4 then
				voice.TimePosition = 0
				voice:Play()
			end
		end)
	end
end

return Radio

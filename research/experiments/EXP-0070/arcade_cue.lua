-- Trace Pyron's CPS-II stage cue or capture the same sound-test code.
local machine = manager.machine
local cpu = machine.devices[":maincpu"].spaces["program"]
local screen = machine.screens[":screen"]
local system = machine.ioport.ports[":IN2"].fields
local player = machine.ioport.ports[":IN0"].fields
local out = assert(os.getenv("NWD_BGM_OUT"))
local trial = assert(os.getenv("NWD_BGM_TRIAL"))
assert(trial == "mirror" or trial == "service")

local frame = 0
local presses = {}
local releases = {}
local shots = {}

local function schedule(field, ...)
    for _, at in ipairs({...}) do
        presses[at] = presses[at] or {}
        table.insert(presses[at], field)
    end
end

if trial == "mirror" then
    schedule(system["Coin 1"], 1100, 1115)
    schedule(system["1 Player Start"], 1150)
    schedule(system["2 Players Start"], 1200)
    schedule(player["P2 Right"], 1420, 1440, 1460)
    schedule(player["P2 Button 1"], 1480, 1680)
    schedule(player["P1 Button 1"], 1500, 1650, 1680)
    schedule(player["P1 Right"], 1520, 1540, 1560, 1580)
    schedule(player["P1 Down"], 1600)
    shots[1633] = "mirror-select.png"
    shots[2280] = "mirror-fight.png"
else
    schedule(system["Service Mode"], 600)
    schedule(player["P1 Down"], 730, 747)
    schedule(player["P1 Button 1"], 775, 1000)
    schedule(player["P1 Up"], 930)
    schedule(player["P1 Right"], 950, 965, 980)
    shots[995] = "service-code.png"
end

-- Keep these handles reachable for the duration of the run.
arcade_cue_tap = cpu:install_write_tap(0x618002, 0x618003, "cue", function(_, data, mask)
    local code = data & mask & 0xff
    if code ~= 0 and frame >= 1000 then
        print(string.format("%d %02X", frame, code))
    end
end)

arcade_cue_subscription = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    for _, field in ipairs(releases[frame] or {}) do field:set_value(0) end
    releases[frame] = nil

    if trial == "service" and frame == 1000 then
        assert(machine.sound:start_recording(out .. "/pyron-service.wav"))
    end
    for _, field in ipairs(presses[frame] or {}) do field:set_value(1) end
    releases[frame + 2] = presses[frame]
    if shots[frame] then
        assert(not screen:snapshot(out .. "/" .. shots[frame]))
    end
    if trial == "service" and frame == 9000 then
        machine.sound:stop_recording()
        machine:exit()
    end
end)

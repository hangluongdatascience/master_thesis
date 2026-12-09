param(
    [ValidateRange(1,50)][int]$BatchSize = 40,
    [switch]$PilotOnly,
    [switch]$SkipPilot
)

$ErrorActionPreference = 'Stop'
$data = Join-Path (Split-Path $PSScriptRoot -Parent) 'confidential_real_data/real_data'
$nodes = @(Import-Csv -LiteralPath (Join-Path $data 'location_mapping_by_row.csv'))
if ($nodes.Count -lt 10) { throw 'At least 10 nodes are required for the pilot.' }
foreach ($node in $nodes) {
    $latitude, $longitude = $node.real_latlong.Trim('(',')').Split(',').Trim()
    $node | Add-Member -NotePropertyName osrm_coord -NotePropertyValue "$longitude,$latitude"
}

function Write-MatrixBlock($origins, $destinations, $writer) {
    $coordinates = (@($origins.osrm_coord) + @($destinations.osrm_coord)) -join ';'
    $sources = (0..($origins.Count - 1)) -join ';'
    $targets = ($origins.Count..($origins.Count + $destinations.Count - 1)) -join ';'
    $uri = "http://127.0.0.1:5000/table/v1/driving/${coordinates}?annotations=distance&sources=$sources&destinations=$targets"
    $response = Invoke-RestMethod -Uri $uri -TimeoutSec 120
    if ($response.code -ne 'Ok' -or $response.distances.Count -ne $origins.Count) {
        throw 'Unexpected OSRM response.'
    }
    $missing = 0
    for ($i = 0; $i -lt $origins.Count; $i++) {
        $a = $origins[$i]
        if ($response.distances[$i].Count -ne $destinations.Count) { throw 'Unexpected OSRM row length.' }
        for ($j = 0; $j -lt $destinations.Count; $j++) {
            $b = $destinations[$j]
            $distance = $response.distances[$i][$j]
            if ($null -eq $distance) {
                $missing++
                $meters = ''
            } else {
                $meters = ([double]$distance).ToString([Globalization.CultureInfo]::InvariantCulture)
            }
            $writer.WriteLine(('"{0}","{1}","{2}","{3}",{4}' -f $a.encoded_name,$a.real_latlong,$b.encoded_name,$b.real_latlong,$meters))
        }
    }
    return $missing
}

function Write-DistanceMatrix($matrixNodes, [int]$size, [string]$filename) {
    $path = Join-Path $data $filename
    $temp = "$path.partial"
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $writer = [IO.StreamWriter]::new($temp, $false, [Text.UTF8Encoding]::new($true))
    $missing = 0
    $batch = 0
    $blocksPerAxis = [int][math]::Ceiling($matrixNodes.Count / $size)
    $blocks = $blocksPerAxis * $blocksPerAxis
    try {
        $writer.WriteLine('origin_encoded_name,origin_real_latlong,destination_encoded_name,destination_real_latlong,distance_m')
        for ($i = 0; $i -lt $matrixNodes.Count; $i += $size) {
            $origins = @($matrixNodes[$i..([math]::Min($i + $size, $matrixNodes.Count) - 1)])
            for ($j = 0; $j -lt $matrixNodes.Count; $j += $size) {
                $destinations = @($matrixNodes[$j..([math]::Min($j + $size, $matrixNodes.Count) - 1)])
                $missing += Write-MatrixBlock $origins $destinations $writer
                $batch++
                if ($batch -eq 5 -or ($batch % 50 -eq 0)) {
                    $estimate = $timer.Elapsed.TotalSeconds * $blocks / $batch
                    Write-Host ('Batch {0}/{1}. Estimated total seconds {2:N1}' -f $batch,$blocks,$estimate)
                }
            }
        }
    } finally {
        $writer.Dispose()
    }
    Move-Item -LiteralPath $temp -Destination $path -Force
    Write-Host ('{0} pairs, {1} unreachable, {2:N3} seconds' -f ($matrixNodes.Count * $matrixNodes.Count),$missing,$timer.Elapsed.TotalSeconds)
}

$sample = @(0..9 | ForEach-Object { $nodes[[int][math]::Floor($_ * ($nodes.Count - 1) / 9)] })
if (!$SkipPilot) {
    Write-DistanceMatrix $sample 10 'road_distances_pilot_10x10.csv'
}
if (!$PilotOnly) {
    Write-DistanceMatrix $nodes $BatchSize 'road_distances_full.csv'
}

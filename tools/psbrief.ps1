# Count the full pipeline and emit a bounded JSON sample. Use only on nonsecret data.
[CmdletBinding()]
param(
    [Parameter(ValueFromPipeline=$true)][AllowNull()][object]$InputObject,
    [ValidateRange(1,30)][int]$First=5,
    [ValidateRange(0,10)][int]$Last=2,
    [ValidateCount(1,8)][string[]]$Property=@('FullName','Length')
)
begin {
    $head = [System.Collections.Generic.List[object]]::new()
    $tail = [System.Collections.Generic.Queue[object]]::new()
    $total = 0
    foreach ($field in $Property) {
        if ($field -notmatch '^[a-zA-Z_][a-zA-Z0-9_]*$') { throw 'Specify simple property names.' }
    }
}
process {
    if ($null -ne $InputObject) {
        $total++
        if ($total -le $First) { $head.Add($InputObject) }
        elseif ($Last -gt 0) {
            if ($tail.Count -ge $Last) { [void]$tail.Dequeue() }
            $tail.Enqueue($InputObject)
        }
    }
}
end {
    $sample = @(
        foreach ($entry in ($head.ToArray() + $tail.ToArray())) {
            $values = [ordered]@{}
            foreach ($field in $Property) {
                $prop = $entry.PSObject.Properties[$field]
                if ($null -eq $prop) { throw "Missing property $field in selected rows." }
                $value = $prop.Value
                if ($null -ne $value -and -not $value.GetType().IsPrimitive) {
                    $value = [string]$value
                    if ($value.Length -gt 240) { $value = $value.Substring(0,237)+'...' }
                }
                $values[$field] = $value
            }
            [pscustomobject]$values
        }
    )
    [pscustomobject]@{count=$total; omitted=$total-$sample.Count; sample=$sample} | ConvertTo-Json -Compress -Depth 4
}

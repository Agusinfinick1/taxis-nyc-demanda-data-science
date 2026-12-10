$p = New-Object -ComObject PowerPoint.Application
$d = $p.Presentations.Open("C:\Proyectos claude\trabajo_final_ds\Presentacion_Trabajo_final.pptx", $true, $false, $false)
$d.Export("C:\Proyectos claude\trabajo_final_ds\resultados\ppt_check", "PNG", 960, 540)
$d.Close(); $p.Quit()

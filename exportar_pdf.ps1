$w = New-Object -ComObject Word.Application; $w.Visible = $false
$d = $w.Documents.Open("C:\Proyectos claude\trabajo_final_ds\Trabajo_final_Data_Science.docx")
$d.TablesOfContents.Item(1).Update(); $d.Fields.Update() | Out-Null
$d.Save()
$d.ExportAsFixedFormat("C:\Proyectos claude\trabajo_final_ds\Trabajo_final_Data_Science.pdf", 17)
"paginas: " + $d.ComputeStatistics(2)
$d.Close(0); $w.Quit()

set inputPath to "/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/spring_2024_color_trends_pantone_references_nbs_enriched_20261202.xlsx"
set outputPath to "/tmp/spring_2024_color_trends_nbs_enriched_20261202.pdf"

tell application "Numbers"
	set sourceDocument to open POSIX file inputPath
	export sourceDocument to POSIX file outputPath as PDF
	close sourceDocument saving no
end tell

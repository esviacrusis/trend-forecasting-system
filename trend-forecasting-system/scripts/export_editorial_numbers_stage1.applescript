set inputPath to "/Users/eric/Downloads/Editorial_Trending_Colors_2023_2025_RetainedOneSheet.numbers"
set outputPath to "/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/editorial_source_from_numbers_20261202.csv"

tell application "Numbers"
	set sourceDocument to open POSIX file inputPath
	export sourceDocument to POSIX file outputPath as CSV
	close sourceDocument saving no
end tell

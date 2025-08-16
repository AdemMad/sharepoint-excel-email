SELECT 
    CONCAT(
        DATENAME(WEEKDAY, Date), 
        ', ', 
        DATENAME(MONTH, Date),
        ' ', 
        CASE WHEN DAY(Date) IN (1, 21, 31) THEN CONCAT(DAY(Date), 'st') 
        WHEN DAY(Date) IN (2, 22)  then CONCAT(DAY(Date), 'nd') 
        WHEN DAY(Date) IN (3, 23) then CONCAT(DAY(Date), 'rd') ELSE CONCAT(DAY(Date), 'th') END, 
        ' at ',
        RIGHT(DATEADD(HOUR, 1, Date), 7)
    )
FROM dbo.Table
WHERE (YEAR = 2025 OR YEAR = 2026) and name = 'xxx' AND name LIKE '%{name}%';
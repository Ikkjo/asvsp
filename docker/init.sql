CREATE TABLE monthly (
    city text, period date, pm10 real, pm25 real, temperature real, wind real, hours integer,
    PRIMARY KEY (city, period)
);
CREATE TABLE live (
    hour_utc timestamptz, country text, location_id bigint, city text,
    pm10 real, pm25 real, readings integer, quarters integer, p90 real,
    last_event timestamptz, PRIMARY KEY (hour_utc, country, location_id)
);
CREATE ROLE dashboard LOGIN;
GRANT SELECT ON monthly, live TO dashboard;
\getenv dashboard_password DASHBOARD_PASSWORD
ALTER ROLE dashboard PASSWORD :'dashboard_password';

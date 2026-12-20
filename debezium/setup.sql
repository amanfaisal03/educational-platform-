-- Run with psql after the application tables exist.
\set ON_ERROR_STOP on
BEGIN;

SELECT 'CREATE ROLE debezium LOGIN REPLICATION'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'debezium')
\gexec
\password debezium

GRANT CONNECT ON DATABASE platformdb TO debezium;
GRANT USAGE ON SCHEMA public TO debezium;
GRANT SELECT ON public.grades, public.courses, public.units, public.lessons TO debezium;

SELECT 'CREATE PUBLICATION educational_publication FOR TABLE public.grades, public.courses, public.units, public.lessons'
WHERE NOT EXISTS (SELECT FROM pg_publication WHERE pubname = 'educational_publication')
\gexec

CREATE TABLE IF NOT EXISTS public.debezium_signal (
    id text PRIMARY KEY,
    type text NOT NULL,
    data text
);
GRANT SELECT, INSERT ON public.debezium_signal TO debezium;
SELECT 'ALTER PUBLICATION educational_publication ADD TABLE public.debezium_signal'
WHERE NOT EXISTS (
    SELECT FROM pg_publication_tables WHERE pubname = 'educational_publication'
    AND schemaname = 'public' AND tablename = 'debezium_signal'
)
\gexec
COMMIT;

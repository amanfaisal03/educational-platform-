\set ON_ERROR_STOP on
BEGIN;

SELECT 'CREATE ROLE debezium LOGIN REPLICATION'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'debezium')
\gexec
\password debezium

GRANT CONNECT ON DATABASE platformdb TO debezium;
GRANT USAGE ON SCHEMA public TO debezium;
GRANT SELECT ON public.grades, public.courses, public.units, public.lessons TO debezium;
GRANT SELECT (id, name, is_deleted) ON public.users TO debezium;
GRANT SELECT (id, type, lesson_id) ON public.materials TO debezium;
GRANT SELECT (id, user_id, course_id, status, expires_at) ON public.user_courses TO debezium;

CREATE TABLE IF NOT EXISTS public.debezium_signal (
    id text PRIMARY KEY,
    type text NOT NULL,
    data text
);
GRANT SELECT, INSERT ON public.debezium_signal TO debezium;

SELECT 'CREATE PUBLICATION educational_publication'
WHERE NOT EXISTS (SELECT FROM pg_publication WHERE pubname = 'educational_publication')
\gexec

ALTER PUBLICATION educational_publication SET TABLE
    public.grades, public.courses, public.units, public.lessons,
    public.users (id, name, is_deleted),
    public.materials (id, type, lesson_id),
    public.user_courses (id, user_id, course_id, status, expires_at),
    public.debezium_signal;
COMMIT;

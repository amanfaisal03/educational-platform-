-- Run once after the connector has loaded the signal table.
INSERT INTO public.debezium_signal (id, type, data)
VALUES (gen_random_uuid(), 'execute-snapshot',
        '{"type":"incremental","data-collections":["public.courses","public.units","public.lessons"]}');

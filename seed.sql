INSERT INTO customers (full_name, email) VALUES
    ('Jane Example', 'jane@example.com'),
    ('Nomsa Example',  'nomsa@example.com'),
    ('Rudo Example',   'rudo@example.com'),
    ('Tendai Example', 'tendai@example.com');

INSERT INTO recipients (customer_id, full_name) VALUES
    (1, 'Chipo Sample'),
    (1, 'Kuda Sample'),
    (2, 'Faith Sample'),
    (3, 'Simba Sample');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
    (1, 1,   10.00,  2.00,   12.00, 'PAID',      now() - INTERVAL '40 days'),
    (1, 2,  100.00,  3.00,  103.00, 'PAID',      now() - INTERVAL '2 days'),
    (1, 1,   50.00,  2.00,   52.00, 'PENDING',   now() - INTERVAL '3 hours'),
    (1, 2,  200.00,  6.00,  206.00, 'FAILED',    now() - INTERVAL '10 days'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',      now() - INTERVAL '5 hours'),
    (2, 3,  300.00,  9.00,  309.00, 'PENDING',   now() - INTERVAL '2 hours'),
    (2, 3,   75.00,  2.25,   77.25, 'CANCELLED', now() - INTERVAL '35 days'),
    (3, 4,  500.00, 15.00,  515.00, 'PENDING',   now() - INTERVAL '10 minutes'),
    (3, 4,   66.67,  2.00,   68.67, 'PAID',      now() - INTERVAL '1 day'),
    (3, 4,  150.00,  4.50,  154.50, 'PAID',      now() - INTERVAL '60 days');
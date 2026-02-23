-- Datos iniciales de prueba. ON CONFLICT evita duplicados al reiniciar.
INSERT INTO patient (id, name, last_name, user_name, email)
VALUES
    ('1', 'John', 'Doe', 'johndoe', 'johndoe@example.com'),
    ('2', 'Jane', 'Doe', 'janedoe', 'janedoe@example.com'),
    ('3', 'Jim', 'Beam', 'jimbeam', 'jimbeam@example.com'),
    ('4', 'Jill', 'Johnson', 'jilljohnson', 'jilljohnson@example.com'),
    ('5', 'Jack', 'Johnson', 'jackjohnson', 'jackjohnson@example.com')
ON CONFLICT (id) DO NOTHING;

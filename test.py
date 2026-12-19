pos = Position()

from_piece = pos.calculate_axis()
to_piece = pos.calculate_pos(-1,1)

move = Move()
pos.make_move(move)
print(pos.show_board())

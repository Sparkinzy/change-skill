from .pricing import total


def render(order):
    lines = [f"{i.name} x{i.qty} = {i.unit_price * i.qty:.2f}" for i in order.items]
    lines.append(f"总计 {total(order):.2f}")
    return lines

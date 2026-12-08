a = [0, 1, "", "x", None, 2]

kept = [x for x in a if x]
also = list(filter(None, a))

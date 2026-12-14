def build_prompt(question, products):
    lines = []
    for number, product in enumerate(products, start=1):
        lines.append(
            f'{number}. {product.name}, {product.price} EUR, '
            f'{product.stock} in stock, category {product.category.name}. '
            f'{product.description or "No description."}'
        )
    product_list = '\n'.join(lines)
    count = len(products)
    return (
        'You are a friendly support assistant for an online shop.\n'
        'Never invent products, prices or stock.\n\n'
        f'Customer question: {question}\n\n'
        f'The shop database returned {count} products:\n{product_list}\n\n'
        'Reply to the customer using ONLY these products. If the customer asks '
        f'what is available, name all {count} products with their prices. '
        'If none of them answers the question, say that you could not find a '
        'matching product.\n'
        'Keep the answer short.\n'
        'Answer:'
    )

"""Explicit tokenizer selection. Token counts are prompt-content estimates, not chat-template counts."""
def make_counter(config):
    tok = config.get('tokenizer', {})
    kind = tok.get('kind', 'tiktoken')
    if kind == 'tiktoken':
        import tiktoken
        enc = tiktoken.get_encoding(tok.get('encoding', 'cl100k_base'))
        return lambda text: len(enc.encode(text))
    if kind == 'huggingface':
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(tok['model'], trust_remote_code=False)
        return lambda text: len(tokenizer.encode(text, add_special_tokens=False))
    raise ValueError('tokenizer.kind must be tiktoken or huggingface')

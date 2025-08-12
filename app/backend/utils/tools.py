class Tools:
    @staticmethod
    def parse_int(val):
        try:
            parsed_val = int(val)
        except:
            parsed_val = None
        return parsed_val


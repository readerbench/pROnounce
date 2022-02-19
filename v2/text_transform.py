class TextTransform:
    """
    Maps labels to integers and vice versa
    """

    def __init__(self, labels: list):
        self.label_map = {}
        self.index_map = {}

        for index, label in enumerate(labels):
            self.label_map[label] = index
            self.index_map[index] = label

    def str_to_int(self, labels):
        """
        Use a label map and convert a label sequence to an integer sequence
        """
        return [self.label_map[label] for label in labels]
        
    def int_to_str(self, ints):
        """
        Use a integer map and convert an integer sequence to a label sequence
        """
        return [self.index_map[index] for index in ints]

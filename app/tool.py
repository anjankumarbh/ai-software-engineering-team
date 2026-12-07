class Tool:

    def __init__(
        self,
        name,
        description,
        function,
        input_model
    ):
        self.name = name
        self.description = description
        self.function = function
        self.input_model = input_model

    def execute(self, arguments):

        if self.input_model is not None:
            validated_data = self.input_model.model_validate(arguments)

            arguments = validated_data.model_dump()

        return self.function(**arguments)

    def get_definition(self):
        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": self.input_model.model_json_schema()
        }
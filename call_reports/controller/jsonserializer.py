from datetime import date, datetime

class Serializables(object):
    
    def jsonSerializer(obj):
        """JSON serializer for objects not serializable by default json code"""
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        pass
    
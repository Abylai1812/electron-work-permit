"""Для создания пользовательского исключения."""


class NumberWorkPermitError(Exception):
   pass


class StatusWorkPermitError(Exception):
   pass


class CrewCompositionWorkPermitError(Exception):
   pass


class SignatureTaskAbsentError(Exception):
   pass


class SignatureStatusError(Exception):
   pass


class SignatureStageError(Exception):
   pass 


class SignatureDuplicateError(Exception):
   pass


class AirAnalysisConsistencyError(Exception):
   pass


class AirQualityParametersEmptyError(Exception):
   pass


class AirAnalysisAbsentError(Exception):
   pass


class ExtensionLimitExceededError(Exception):
   pass


class ExtensionWindowMissedError(Exception):
   pass


class ExtensionConsistencyError(Exception):
   pass
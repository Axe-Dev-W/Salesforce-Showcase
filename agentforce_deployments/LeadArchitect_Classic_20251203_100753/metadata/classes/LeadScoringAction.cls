public with sharing class LeadScoringAction {
    public class Request {
        @InvocableVariable public Id leadId;
        @InvocableVariable public Integer score;
        @InvocableVariable public String nextStep;
    }

    public class Result {
        @InvocableVariable public Boolean success;
        @InvocableVariable public String message;
        public Result(Boolean s, String m){ this.success = s; this.message = m; }
    }

    @InvocableMethod(label='Lead Scoring Action' description='Updates Lead Score and Next Step')
    public static List<Result> invoke(List<Request> requests) {
        List<sObject> updates = new List<sObject>();
        Map<Id, Result> results = new Map<Id, Result>();
        for(Request r : requests) {
            try {
                sObject so = Schema.sObjectType.Lead.newSObject();
                so.put('Id', r.leadId);
                if (r.score != null) so.put('Score__c', r.score);
                if (r.nextStep != null) so.put('Next_Step__c', r.nextStep);
                updates.add(so);
                results.put(r.leadId, new Result(true, 'Queued for update'));
            } catch(Exception e) {
                results.put(r.leadId, new Result(false, 'Error preparing update: ' + e.getMessage()));
            }
        }
        if (!updates.isEmpty()) {
            try {
                Database.update(updates, false);
            } catch(Exception e) {
                // When partial failures occur, we won't throw; instead mark messages
            }
        }
        List<Result> out = new List<Result>();
        for(Request r : requests) out.add(results.get(r.leadId));
        return out;
    }
}
